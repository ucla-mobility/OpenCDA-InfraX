# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla 
from opencda_infra.utils.carla_blueprint_lib import \
    car_blueprint_filter, ped_blueprint_filter, truck_blueprint_filter,\
    van_blueprint_filter, bus_blueprint_filter, cyclist_blueprint_filter
from opencda_infra.utils.yaml_utils import add_current_time, \
                                                save_yaml, load_yaml,\
                                                calculate_frame_rate
from  opencda_infra.utils.misc import get_walker_direction

def test_case():
    test_data = {'Town06':{
                'start':
                 [[15.686121940612793, 34.0614128112793, 1.5262688398361206]
                  ],
                "end:":
                  [[15.693675994873047, 61.282127380371094, 0.8989419937133789]
                   ]}
    }
    return test_data

def test_ai_walker():
    try:
        client = carla.Client("localhost",2000)
        world = client.get_world()

        # import yaml file
        yaml_file = 'opencda_infra/config_yaml/intersection_town06_carla.yaml'
        yaml_param = load_yaml(yaml_file)

        traffic_config = yaml_param['traffic_manager']


        
        blueprint_library = world.get_blueprint_library()
        carla_version = '0.9.12'
        ped_bp_list = ped_blueprint_filter(blueprint_library,
                                           carla_version)
        
        bg_list = []
        
        # start_location = carla.Location(16.160343, y=126.812447, z=0.3)
        # end_location = carla.Location(x=16.009054, y=169.042862, z=1.103810)

        for i,ped_config in enumerate(traffic_config['ped_list']):
            spawn_transform = carla.Transform(
                carla.Location(
                    x=ped_config['spawn_position'][0],
                    y=ped_config['spawn_position'][1],
                    z=ped_config['spawn_position'][2]),
                carla.Rotation(
                    pitch=ped_config['spawn_position'][5],
                    yaw=ped_config['spawn_position'][4],
                    roll=ped_config['spawn_position'][3]))
            
            end_transform = carla.Transform(
                carla.Location(
                    x=ped_config['destination'][0],
                    y=ped_config['destination'][1],
                    z=ped_config['destination'][2]),
                carla.Rotation(
                    pitch=ped_config['destination'][5],
                    yaw=ped_config['destination'][4],
                    roll=ped_config['destination'][3]))
            
            if i == 0:
                end_location = end_transform.location
            
            ped_bp = ped_bp_list[ped_config['model_index']]  
            ped = world.spawn_actor(ped_bp, spawn_transform)      

            if ped_config['ai_control']:

                controller_bp = world.get_blueprint_library().find('controller.ai.walker')
                # world.wait_for_tick()
                ai_controller = world.spawn_actor(controller_bp, carla.Transform(), ped)
                # world.wait_for_tick()
                # make it run
                ai_controller.start()  
                # The following two lines of code need to behind the start() function
                ai_controller.go_to_location(end_transform.location)
                ai_controller.set_max_speed(ped_config['speed'])  # Set the maximum speed
                    
            else:
                walker_control = carla.WalkerControl()
                walker_control.speed = ped_config['speed']
                start_loc = carla.Location(x=ped_config['spawn_position'][0], 
                                           y=ped_config['spawn_position'][1], 
                                           z=ped_config['spawn_position'][2])
                end_loc = carla.Location(x=ped_config['destination'][0], 
                                         y=ped_config['destination'][1], 
                                         z=ped_config['destination'][2])
                direction = get_walker_direction(start_loc,end_loc)
                walker_control.direction = direction
                # make it run 
                ped.apply_control(walker_control)

            bg_list.append(ped)

        while True:
            world.tick()
            current_location = bg_list[0].get_location()
            if current_location.distance(end_location) < 4:  # Close enough to end location
                print("Walker has reached the destination.")
                ai_controller.stop()
                break

    finally:
        print("End of test_ai_walker")
        client.apply_batch([carla.command.DestroyActor(x) for x in bg_list])
        


if __name__ == "__main__":
    test_ai_walker()
