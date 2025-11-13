import argparse
import importlib
import os
import sys
import shutil
import yaml
from itertools import product
from opencda_infra.version import __version__
from opencda_infra.utils.yaml_utils import load_yaml, modify_yaml, find_yaml_file, \
                                        modify_save_path, check_path


def run_scenarios(opt):

    print("Sensor Configurator Version: %s" % __version__)
    try:
        running_scenario = importlib.import_module("opencda_infra.opencda_mod.intersection_carla")
    except ModuleNotFoundError:
        sys.exit(f"ERROR: {opt.scenario}.py not found under opencda_infra/opencda_mod")

    if not opt.batch:
    
        config_yaml_path = os.path.join(os.path.dirname(os.path.realpath(__file__)),
                                'opencda_infra/config_yaml')
        config_yaml = find_yaml_file(config_yaml_path, opt.scenario_name)
        
        base_name = os.path.basename(config_yaml).replace(".yaml", "")
        config_data = load_yaml(config_yaml)

        config_data,output_dir = modify_save_path(config_data,base_name)

        generate_flag = check_path(output_dir, config_data)

        if generate_flag:
            print(f"Running scenario with {base_name}")
            scenario_runner = getattr(running_scenario, "test_scenario")
            scenario_runner(opt, config_yaml)

    else:
        # The following are the batch processing of different scenarios
        present_file = f'opencda_infra.config_yaml.sensor_presets.%s' % opt.scenario_name   
        
        try:
            present_module = importlib.import_module(present_file)
            CAMERA_CONFIGS = present_module.CAMERA_CONFIGS
            LIDAR_CONFIGS = present_module.LIDAR_CONFIGS
            SUN_ANGLES = present_module.SUN_ANGLES
            RANDOM_SEEDs = [0,5,10,15,20] # depends on how many different scenarios you want to run

        except ModuleNotFoundError:
            sys.exit(f"ERROR: {opt.scenario_name}.py not found under opencda_infra/config_yaml/sensor_presets/")        
        
        base_path = os.path.join(os.path.dirname(os.path.realpath(__file__)),
                                 'opencda_infra/config_yaml')
        base_yaml = find_yaml_file(base_path, opt.scenario_name)

        if not os.path.exists(base_yaml):
            sys.exit(f"ERROR: {base_yaml} not found")

        for random_seed in RANDOM_SEEDs:
            for cam_key, lidar_key, sun_key in product(CAMERA_CONFIGS.keys(), LIDAR_CONFIGS.keys(), 
                                                       SUN_ANGLES.keys()):
                modified_yaml, config_data = modify_yaml(base_yaml, cam_key, lidar_key, sun_key,
                                                        CAMERA_CONFIGS, LIDAR_CONFIGS, SUN_ANGLES,
                                                        random_seed)

                # Set correct output folder
                base_name = os.path.basename(base_yaml).replace(".yaml", "")
                scenario_name = f"{base_name}_{cam_key}_{lidar_key}_{sun_key}_s{random_seed}"
                config_data,output_dir = modify_save_path(config_data,scenario_name)

                print(f"output_dir:{output_dir}")

                generate_flag = check_path(output_dir, config_data)
                if generate_flag:
                    print(f"Running scenario with {cam_key}_{lidar_key}_{sun_key}")
                    scenario_runner = getattr(running_scenario, "test_scenario")
                    scenario_runner(opt, modified_yaml)

                if os.path.exists("output"):
                    shutil.move("output", output_dir)

            print("All sensor placement completed!")
        print("All scenarios completed!")


def arg_parse():
    parser = argparse.ArgumentParser(description="OpenCDA scenario runner.")
    parser.add_argument("-s","--scenario_name", type=str, help='Define the name of the scenario you want to test. The given name must'
                             'match one of the yaml file(e.g. single_2lanefree_carla) in '
                             'opencda_infra/config_yaml/ folder')
    parser.add_argument("--record", action="store_true", help="Record the simulation process")
    parser.add_argument("--apply_ml", action="store_true", help="Use ML/DL framework if required")
    parser.add_argument("-v", "--version", type=str, default="0.9.12", help="CARLA simulator version")
    parser.add_argument("--batch", action="store_true", help="Run scenarios in batch mode")

    return parser.parse_args()

if __name__ == "__main__":
    try:
        opt = arg_parse()
        run_scenarios(opt)
    except KeyboardInterrupt:
        print(" - Exited by user.")
