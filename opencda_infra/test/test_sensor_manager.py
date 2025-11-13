# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import os
import argparse
import logging
import time
from opencda_infra.utils.yaml_utils import load_yaml
from opencda_infra.core.sensor_manager import SensorManager,RadarSensor
from opencda_infra.core.intersection_manager import IntersectionManager
from opencda_infra.utils.data_dumper import DataDumper
def argument_check(args):
    file_path = os.path.join(args.path, args.scenario)
    print(file_path)
    
    if args.debug:
        logging.info("File path: %s", file_path)

    if not os.path.exists(file_path):
        logging.error("File path does not exist.")
        raise ValueError("Cannot proceed with incorrect path.")
    else:
        return file_path


def run_sensor_manager(args):
    try:
        # check if argument is valid 
        file_path = argument_check(args)
        # load parameters
        yaml_param = load_yaml(file_path)
        index = 0 

        # connect to carla client and load carla world 
        client = carla.Client(args.host, args.port)
        client.set_timeout(2.0)
        world = client.get_world()

        inter_manager = IntersectionManager(world,yaml_param,index,data_dump=True)

        carla_param = yaml_param['carla_base']    
        # print(carla_param['time_period'])

        # data_dumper = DataDumper(carla_param)

        if args.debug:
            logging.info(inter_manager.center_pos)
        while True:
            inter_manager.run_step()
            if inter_manager.count >= carla_param['time_period']:
                break
        
    finally:
        inter_manager.destroy()

def test_yaml(args):
    """Finish testing the intersection list"""

    if args.debug:
        logging.info("Debug mode is on.")
    
    file_path = argument_check(args)
    yaml_param = load_yaml(file_path)
    index = 0 
    intersect_cfg = yaml_param['intersection_list'][index]

    if args.debug:
        # logging.info("Intersection configuration: %s", intersect_cfg)
        sensor_param = intersect_cfg['sensors']
        lidars_cfg = sensor_param['lidars']
        radar_cfg = sensor_param['radars']

        logging.info('-----')
        logging.info(lidars_cfg['positions'])
        logging.info('0-----')
        logging.info(radar_cfg['positions'])
        # logging.info(radar_cfg['positions'])


def main():

    argparser = argparse.ArgumentParser(
        description='Sensor Manager for CARLA')
    argparser.add_argument(
        '-d', '--debug',
        action='store_true',
        dest='debug',
        help='print debug information')
    argparser.add_argument(
        '--host',
        metavar='H',
        default='127.0.0.1',
        help='IP of the host server (default: 127.0.0.1)')
    argparser.add_argument(
        '-p', '--port',
        metavar='P',
        default=2000,
        type=int,
        help='TCP port to listen to (default: 2000)')
    argparser.add_argument(
        '--path',
        default='./opencda_infra/config_yaml',
        help='Path you want to save spectator pose (default: ~/spectator_pos)')
    argparser.add_argument(
        '-s','--scenario',
        default='default.xml',
        help='Scenario file you want to use (default: default.xml)')

    args = argparser.parse_args()

    log_level = logging.DEBUG if args.debug else logging.INFO
    logging.basicConfig(format='%(levelname)s: %(message)s', level=log_level)

    logging.info('listening to server %s:%s', args.host, args.port)

    try:
        run_sensor_manager(args)
        # test_yaml(args)

    except KeyboardInterrupt:
        print('\nCancelled by user. Bye!')
    except Exception as error:
        logging.exception(error)

if __name__ == "__main__":
    main()
