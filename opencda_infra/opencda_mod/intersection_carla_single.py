# -*- coding: utf-8 -*-
"""
Scenario testing: single vehicle behavior in intersection
"""
# Author: Runsheng Xu <rxx3386@ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import argparse
import os
from opencda_infra.version import __version__
import opencda_infra.opencda_mod.sim_api as sim_api 
# from opencda.scenario_testing.evaluations.evaluate_manager import \
#     EvaluationManager
from opencda_infra.utils.yaml_utils import add_current_time, \
                                                save_yaml, load_yaml,\
                                                calculate_frame_rate
from opencda_infra.utils.dictionary_creator import find_sensor_groups
from opencda_infra.core.opencda_lib.cav_world import CavWorld

def get_data_dump_path(scenario_params):
    """ Generate the correct data dump path based on scenario parameters. """
    save_time = scenario_params["save_time"]  # Use correctly formatted name
    current_path = os.getcwd()
    return os.path.join(current_path, "data_dumping", save_time)


def test_scenario(opt, config_yaml):
    try:
        # Load and process scenario parameters
        scenario_params = load_yaml(config_yaml)

        # Extract identifiers from the YAML file name
        base_name = os.path.basename(config_yaml).replace(".yaml", "")
        cam_key, lidar_key, sun_key = base_name.split("_")[-3:]

        # Ensure correct naming
        save_time = f"{base_name}_{cam_key}_{lidar_key}_{sun_key}"

        # Store it in scenario_params
        scenario_params["save_time"] = save_time  # Ensure correct output folder name

        # Update frame rate and weather conditions
        add_current_time(scenario_params['world'])
        scenario_params = calculate_frame_rate(scenario_params)

        # Get the correct output folder path
        data_dump_path = get_data_dump_path(scenario_params)
        scenario_params["output_directory"] = data_dump_path  # Override timestamp-based path

        # Ensure the output directory exists
        if not os.path.exists(data_dump_path):
            os.makedirs(data_dump_path)
            print(f"Created directory: {data_dump_path}")

        # Save the modified YAML file in the correct output directory
        modified_yaml_path = os.path.join(data_dump_path, 'data_protocol.yaml')
        save_yaml(scenario_params, modified_yaml_path)
        print(f"Saved data_protocol to {modified_yaml_path}")

        # Start recording if enabled
        if opt.record:
            save_log_name = os.path.join(data_dump_path, 'simulation_record.log')
            scenario_manager.client.start_recorder(save_log_name, True)

        # Create scenario manager
        cav_world = CavWorld(opt.apply_ml)
        scenario_manager = sim_api.ScenarioManager(
            scenario_params, opt.apply_ml, opt.version,
            town=scenario_params['world']['town'], cav_world=cav_world
        )

        traffic_manager, bg_list = scenario_manager.create_bg_traffic()
        groups = find_sensor_groups(scenario_params, distance_threshold=1.0)
        rsu_list = scenario_manager.create_intersection_manager(group=groups, data_dump=scenario_params['file_save'])

        # Move spectator
        spectator = scenario_manager.world.get_spectator()
        spectator.set_transform(carla.Transform(
            carla.Location(*scenario_params['world']['spectator_pos'][:3]),
            carla.Rotation(*scenario_params['world']['spectator_pos'][3:])
        ))

        # Run simulation loop
        while True:
            scenario_manager.tick()

            for rsu in rsu_list:
                rsu.update_info()
                rsu.run_step()

            print(scenario_manager.count)
            if scenario_manager.count >= scenario_params['world']['time_period']:
                break

    finally:
        if opt.record:
            scenario_manager.client.stop_recorder()

        scenario_manager.close()
        for r in rsu_list:
            r.destroy()
        for v in bg_list:
            v.destroy()
