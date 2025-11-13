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
from opencda_infra.core.opencda_lib.cav_world import CavWorld

def get_data_dump_path(scenario_params):
    # get current path
    current_path = os.path.dirname(os.path.realpath(__file__))
    data_dump_path = os.path.join(current_path,
                                    '../../data_dumping',
                                    scenario_params['current_time'])
    return data_dump_path

def test_scenario(opt,config_yaml):
    try:
        # load and process scenario parameters
        scenario_params = load_yaml(config_yaml)
        add_current_time(scenario_params['world'])
        scenario_params = calculate_frame_rate(scenario_params)

        # create CAV world
        cav_world = CavWorld(opt.apply_ml)

        save_flag = scenario_params['file_save']
        # assign parameters
        mytown = scenario_params['world']['town']
        spectator_pos = scenario_params['world']['spectator_pos']
        time_period = scenario_params['world']['time_period']

        # create scenario manager
        scenario_manager = sim_api.ScenarioManager(scenario_params,
                                                    opt.apply_ml,
                                                    opt.version,
                                                    town=mytown,
                                                    cav_world=cav_world)

        if scenario_params['file_save']:
            data_dump_path = get_data_dump_path(scenario_params)
            if not os.path.exists(data_dump_path):
                os.makedirs(data_dump_path)
                print("{} has been created".format(data_dump_path))

            save_yaml_name = os.path.join(data_dump_path,
                                        'data_protocol.yaml')
            save_yaml(scenario_params, save_yaml_name)
            print("Save data_protocol to {}".format(save_yaml_name))

        if opt.record:
            save_log_name = os.path.join(data_dump_path,
                                        'single_town06_carla.log')
            scenario_manager.client. \
                start_recorder(save_log_name, True)
        
        #create intersection list
        rsu_list = \
            scenario_manager.create_intersection_manager(data_dump=save_flag)
        
        traffic_config = scenario_manager.scenario_params['traffic_manager']
        
        print("----------")
        print(traffic_config)
        print("----------")
        # set spectator only once
        spectator = scenario_manager.world.get_spectator()
        spectator.set_transform(carla.Transform(
            carla.Location(
            x=spectator_pos[0],
            y=spectator_pos[1],
            z=spectator_pos[2]
        ),carla.Rotation(
            pitch=spectator_pos[3], 
            yaw=spectator_pos[4], 
            roll=spectator_pos[5]
        )))

        while True:
            scenario_manager.tick()

            for rsu in rsu_list:
                rsu.update_info()
                rsu.run_step()

            print(scenario_manager.count)

            if scenario_manager.count >= time_period:
                break
        
    finally:
        if opt.record:
            scenario_manager.client.stop_recorder()

        scenario_manager.close()

        for r in rsu_list:
            r.destroy()

def run_scenario(opt, config_yaml):
    try:
        scenario_params = load_yaml(config_yaml)
        scenario_params = add_current_time(scenario_params)

        # create CAV world
        cav_world = CavWorld(opt.apply_ml)

        # create scenario manager
        scenario_manager = sim_api.ScenarioManager(scenario_params,
                                                   opt.apply_ml,
                                                   opt.version,
                                                   town='Town06',
                                                   cav_world=cav_world)

        if opt.record:
            scenario_manager.client. \
                start_recorder("single_town06_carla.log", True)

        # single_cav_list = \
        #     scenario_manager.create_vehicle_manager(application=['single'],
        #                                             data_dump=True)

        

        rsu_list = \
            scenario_manager.create_intersection_manager(data_dump=True)

        # create background traffic in carla
        traffic_manager, bg_list = \
            scenario_manager.create_bg_traffic()

        # create evaluation manager
        # eval_manager = \
        #     EvaluationManager(scenario_manager.cav_world,
        #                       script_name='coop_town06',
        #                       current_time=scenario_params['current_time'])

        spectator = scenario_manager.world.get_spectator()

        # save the data collection protocol to the folder
        current_path = os.path.dirname(os.path.realpath(__file__))
        save_yaml_name = os.path.join(current_path,
                                      '../../data_dumping',
                                      scenario_params['current_time'],
                                      'data_protocol.yaml')
        save_yaml(scenario_params, save_yaml_name)

        while True:
            scenario_manager.tick()
            # transform = single_cav_list[0].vehicle.get_transform()
            spectator_pos = scenario_manager.scenario_params['world']['spectator_pos']
            spectator.set_transform(carla.Transform(
                carla.Location(
                    x=spectator_pos[0],
                    y=spectator_pos[1],
                    z=spectator_pos[2]),
                carla.Rotation(
                    pitch=spectator_pos[5],
                    yaw=spectator_pos[4],
                    roll=spectator_pos[3])))

            for rsu in rsu_list:
                rsu.update_info()
                rsu.run_step()

    finally:
        # eval_manager.evaluate()

        if opt.record:
            scenario_manager.client.stop_recorder()

        scenario_manager.close()

        # for v in single_cav_list:
        #     v.destroy()
        for r in rsu_list:
            r.destroy()
        for v in bg_list:
            v.destroy()



