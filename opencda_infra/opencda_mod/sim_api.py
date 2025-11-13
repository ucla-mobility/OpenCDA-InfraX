# -*- coding: utf-8 -*-
"""
Utilize scenario manager to manage CARLA simulation construction. This script
is used for carla simulation only, and if you want to manage the Co-simulation,
please use cosim_api.py.
"""
# Author: Runsheng Xu <rxx3386@ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import math
import random
import sys
from random import shuffle

import carla
import numpy as np

from opencda_infra.utils.carla_blueprint_lib import \
    car_blueprint_filter, ped_blueprint_filter, truck_blueprint_filter,\
    van_blueprint_filter, bus_blueprint_filter, cyclist_blueprint_filter, check_matched_model_name

from opencda_infra.core.intersection_manager import IntersectionManager
from opencda_infra.utils.weather_manager import WeatherManager
from opencda_infra.core.vehicle_manager import VehicleManager
from  opencda_infra.utils.misc import get_walker_direction, modify_actor_id
from opencda_infra.utils.carla_blueprint_lib import (
    car_blueprint_filter,
    van_blueprint_filter,
    truck_blueprint_filter,
    cyclist_blueprint_filter
)

# from opencda.core.common.vehicle_manager import VehicleManager
# from opencda.core.application.platooning.platooning_manager import \
#     PlatooningManager
# from opencda.core.common.rsu_manager import RSUManager
# from opencda.scenario_testing.utils.customized_map_api import \
#     load_customized_world, bcolors

class ScenarioManager:
    """
    The manager that controls simulation construction, backgound traffic
    generation and CAVs spawning.

    Parameters
    ----------
    scenario_params : dict
        The dictionary contains all simulation configurations.

    carla_version : str
        CARLA simulator version, it currently supports 0.9.11 and 0.9.12

    xodr_path : str
        The xodr file to the customized map, default: None.

    town : str
        Town name if not using customized map, eg. 'Town06'.

    apply_ml : bool
        Whether need to load dl/ml model(pytorch required) in this simulation.

    Attributes
    ----------
    client : carla.client
        The client that connects to carla server.

    world : carla.world
        Carla simulation server.

    origin_settings : dict
        The origin setting of the simulation server.

    cav_world : opencda object
        CAV World that contains the information of all CAVs.

    carla_map : carla.map
        Car;a HD Map.

    """

    def __init__(self, scenario_params,
                 apply_ml,
                 carla_version,
                 xodr_path=None,
                 town=None,
                 cav_world=None):
        self.scenario_params = scenario_params
        self.carla_version = carla_version

        simulation_config = scenario_params['world']
        self.simulation_config = simulation_config
        # set random seed if stated
        # Warning： Not sure what this is for
        if 'seed' in simulation_config:
            # np.random.seed(simulation_config['seed'])
            random.seed(simulation_config['seed'])

        self.client = \
            carla.Client('localhost', simulation_config['client_port'])
        self.client.set_timeout(10.0)

        # if xodr_path:
        #     self.world = load_customized_world(xodr_path, self.client)
        # elif town:
        #     try:
        #         self.world = self.client.load_world(town)
        #     except RuntimeError:
        #         print(
        #             f"{bcolors.FAIL} %s is not found in your CARLA repo! "
        #             f"Please download all town maps to your CARLA "
        #             f"repo!{bcolors.ENDC}" % town)
        # else:
        #     self.world = self.client.get_world()
        
        if town:
            self.world = self.client.load_world(town)
        else:
            self.world = self.client.get_world()

        if not self.world:
            sys.exit('World loading failed')

        self.origin_settings = self.world.get_settings()
        new_settings = self.world.get_settings()

        if simulation_config['sync_mode']:
            new_settings.synchronous_mode = True
            new_settings.fixed_delta_seconds = \
                simulation_config['fixed_delta_seconds']
        else:
            sys.exit(
                'ERROR: Current version only supports sync simulation mode')

        self.world.apply_settings(new_settings)

        # set weather
        weather = self.set_weather(simulation_config['weather'])
        self.world.set_weather(weather)
        self.my_weather = WeatherManager(simulation_config['weather'])

        self.cav_world = cav_world
        self.carla_map = self.world.get_map()
        self.apply_ml = apply_ml
        self.count = 0

    @staticmethod
    def set_weather(weather_settings):
        """
        Set CARLA weather params.

        Parameters
        ----------
        weather_settings : dict
            The dictionary that contains all parameters of weather.

        Returns
        -------
        The CARLA weather setting.
        """
        weather = carla.WeatherParameters(
            sun_altitude_angle=weather_settings['sun_altitude_angle'],
            cloudiness=weather_settings['cloudiness'],
            precipitation=weather_settings['precipitation'],
            precipitation_deposits=weather_settings['precipitation_deposits'],
            wind_intensity=weather_settings['wind_intensity'],
            fog_density=weather_settings['fog_density'],
            fog_distance=weather_settings['fog_distance'],
            fog_falloff=weather_settings['fog_falloff'],
            wetness=weather_settings['wetness']
        )
        return weather

    def create_vehicle_manager(self, application,
                               traffic_manager,
                               save_time='',
                               map_helper=None,
                               data_dump=False):
        """
        Create a list of single CAVs.

        Parameters
        ----------
        application : list
            The application purpose, a list, eg. ['single'], ['platoon'].

        map_helper : function
            A function to help spawn vehicle on a specific position in
            a specific map.

        data_dump : bool
            Whether to dump sensor data.

        Returns
        -------
        single_cav_list : list
            A list contains all single CAVs' vehicle manager.
        """
        print('Creating single CAVs.')
        single_cav_list = []

        cav_config_list = self.scenario_params['single_cav_list']

        for i, cav_config in enumerate(cav_config_list):
            vehicle_model = cav_config['type']
            vehicle_appearance = cav_config['appearance_config']

            vehicle_model = check_matched_model_name(self.carla_version, vehicle_model)
            if vehicle_model is None:
                print(f"Vehicle model {cav_config['type']} is not supported. \
                        Please check name in opencda_infra.utils.carla_blueprint_lib")
                raise ValueError("The vehicle model is not supported.")

            cav_vehicle_bp = \
                self.world.get_blueprint_library().find(vehicle_model)
            
            # set vehicle bp attributes
            cav_color = vehicle_appearance['color']
            cav_id = cav_config['id']

            cav_vehicle_bp.set_attribute('color', cav_color)
            cav_vehicle_bp.set_attribute('role_name',cav_id)   

            # get spawn transform
            spawn_transform = carla.Transform(
                carla.Location(
                    x=cav_config['spawn_position'][0],
                    y=cav_config['spawn_position'][1],
                    z=cav_config['spawn_position'][2]),
                carla.Rotation(
                    pitch=cav_config['spawn_position'][5],
                    yaw=cav_config['spawn_position'][4],
                    roll=cav_config['spawn_position'][3]))       

            vehicle = self.world.spawn_actor(cav_vehicle_bp, spawn_transform)  
  

            #! create vehicle manager for each cav (need to check from here)
            vehicle_manager = VehicleManager(
                vehicle, self.scenario_params['world'],
                cav_config, application,
                self.carla_map, self.world,
                self.cav_world,traffic_manager,
                save_time=save_time,
                data_dump=data_dump)

            print('created scenrario manager')
            if self.world.get_settings().synchronous_mode:
                self.world.tick()
                print("tick1")

            # vehicle_manager.v2x_manager.set_platoon(None)

            # destination = carla.Location(x=cav_config['destination'][0],
            #                              y=cav_config['destination'][1],
            #                              z=cav_config['destination'][2])
            # vehicle_manager.update_info()
            # vehicle_manager.set_destination(
            #     vehicle_manager.vehicle.get_location(),
            #     destination,
            #     clean=True)

            single_cav_list.append(vehicle_manager)

        return single_cav_list

    # def create_platoon_manager(self, map_helper=None, data_dump=False):
    #     """
    #     Create a list of platoons.

    #     Parameters
    #     ----------
    #     map_helper : function
    #         A function to help spawn vehicle on a specific position in a
    #         specific map.

    #     data_dump : bool
    #         Whether to dump sensor data.

    #     Returns
    #     -------
    #     single_cav_list : list
    #         A list contains all single CAVs' vehicle manager.
    #     """
    #     print('Creating platoons/')
    #     platoon_list = []
    #     self.cav_world = CavWorld(self.apply_ml)

    #     # we use lincoln as default choice since our UCLA mobility lab use the
    #     # same car
    #     default_model = 'vehicle.lincoln.mkz2017' \
    #         if self.carla_version == '0.9.11' else 'vehicle.lincoln.mkz_2017'

    #     cav_vehicle_bp = \
    #         self.world.get_blueprint_library().find(default_model)

    #     # create platoons
    #     for i, platoon in enumerate(
    #             self.scenario_params['scenario']['platoon_list']):
    #         platoon_manager = PlatooningManager(platoon, self.cav_world)
    #         for j, cav in enumerate(platoon['members']):
    #             if 'spawn_special' not in cav:
    #                 spawn_transform = carla.Transform(
    #                     carla.Location(
    #                         x=cav['spawn_position'][0],
    #                         y=cav['spawn_position'][1],
    #                         z=cav['spawn_position'][2]),
    #                     carla.Rotation(
    #                         pitch=cav['spawn_position'][5],
    #                         yaw=cav['spawn_position'][4],
    #                         roll=cav['spawn_position'][3]))
    #             else:
    #                 spawn_transform = map_helper(self.carla_version,
    #                                              *cav['spawn_special'])

    #             cav_vehicle_bp.set_attribute('color', '0, 0, 255')
    #             vehicle = self.world.spawn_actor(cav_vehicle_bp,
    #                                              spawn_transform)

    #             # create vehicle manager for each cav
    #             vehicle_manager = VehicleManager(
    #                 vehicle, cav, ['platooning'],
    #                 self.carla_map, self.cav_world,
    #                 current_time=self.scenario_params['current_time'],
    #                 data_dumping=data_dump)

    #             # add the vehicle manager to platoon
    #             if j == 0:
    #                 platoon_manager.set_lead(vehicle_manager)
    #             else:
    #                 platoon_manager.add_member(vehicle_manager, leader=False)

    #         self.world.tick()
    #         destination = carla.Location(x=platoon['destination'][0],
    #                                      y=platoon['destination'][1],
    #                                      z=platoon['destination'][2])

    #         platoon_manager.set_destination(destination)
    #         platoon_manager.update_member_order()
    #         platoon_list.append(platoon_manager)

    #     return platoon_list

    def create_intersection_manager(self, data_dump=False):
        """
        Create a list of RSU.

        Parameters
        ----------
        data_dump : bool
            Whether to dump sensor data.

        Returns
        -------
        rsu_list : list
            A list contains all rsu managers..
        """    

        print("Create intersection manager")
        rsu_list = []

        if self.scenario_params['rsu_list'] is None or self.scenario_params['rsu_list'] == []:
            return rsu_list # return empty list if rsu_list is None or empty list
        else:
            self.scenario_params['rsu_list'] = modify_actor_id(self.scenario_params['rsu_list'],
                                                            self.scenario_params['world'])


            for index, rsu_config in enumerate(
                self.scenario_params['rsu_list']):
                rsu_manager = IntersectionManager(self.world,
                                                self.scenario_params['world'],
                                                rsu_config,
                                                data_dump)
                rsu_list.append(rsu_manager)
            return rsu_list
    
    # def create_rsu_manager(self, data_dump):
    #     """
    #     Create a list of RSU.

    #     Parameters
    #     ----------
    #     data_dump : bool
    #         Whether to dump sensor data.

    #     Returns
    #     -------
    #     rsu_list : list
    #         A list contains all rsu managers..
    #     """
    #     print('Creating RSU.')
    #     rsu_list = []
    #     for i, rsu_config in enumerate(
    #             self.scenario_params['scenario']['rsu_list']):

    #         rsu_manager = RSUManager(self.world, rsu_config,
    #                                  self.carla_map,
    #                                  self.cav_world,
    #                                  self.scenario_params['current_time'],
    #                                  data_dump)

    #         rsu_list.append(rsu_manager)

    #     return rsu_list

    def spawn_adv_vehicles_by_list(self,tm, traffic_config, bg_list):
        blueprint_library = self.world.get_blueprint_library()

        car_bp_list = car_blueprint_filter(blueprint_library,
                                            self.carla_version)

        truck_bp_list = truck_blueprint_filter(blueprint_library,
                                               self.carla_version)
        van_bp_list = van_blueprint_filter(blueprint_library,
                                           self.carla_version)
        bus_bp_list = bus_blueprint_filter(blueprint_library,
                                           self.carla_version)
        cyclist_bp_list = cyclist_blueprint_filter(blueprint_library,
                                                   self.carla_version)
        
        for i, vehicle_config in enumerate(traffic_config['veh_list']):
            if vehicle_config['class'] == 'car':
                bp_list = car_bp_list
            elif vehicle_config['class'] == 'truck':
                bp_list = truck_bp_list
            elif vehicle_config['class'] == 'van':
                bp_list = van_bp_list
            elif vehicle_config['class'] == 'bus':
                bp_list = bus_bp_list
            elif vehicle_config['class'] == 'cyclist':
                bp_list = cyclist_bp_list
            else:
                raise ValueError("The model is not supported.")
            
            spawn_transform = carla.Transform(
                carla.Location(
                    x=vehicle_config['spawn_position'][0],
                    y=vehicle_config['spawn_position'][1],
                    z=vehicle_config['spawn_position'][2]),
                carla.Rotation(
                    pitch=vehicle_config['spawn_position'][5],
                    yaw=vehicle_config['spawn_position'][4],
                    roll=vehicle_config['spawn_position'][3]))
            
            vehicle_bp = bp_list[vehicle_config['model_index']]

            if vehicle_config['color'] == 'random':                
                color = random.choice(
                    vehicle_bp.get_attribute('color').recommended_values)
                vehicle_bp.set_attribute('color', color)
            elif vehicle_config['color'] == 'white':
                vehicle_bp.set_attribute('color', '255, 255, 255')
            elif vehicle_config['color'] == 'black':
                vehicle_bp.set_attribute('color', '0, 0, 0')
            elif vehicle_config['color'] == 'gray':
                vehicle_bp.set_attribute('color', '128, 128, 128')
            elif vehicle_config['color'] == 'red':
                vehicle_bp.set_attribute('color', '255, 0, 0')
            elif vehicle_config['color'] == 'green':
                vehicle_bp.set_attribute('color', '0, 255, 0')
            elif vehicle_config['color'] == 'blue':
                vehicle_bp.set_attribute('color', '0, 0, 255')
            elif vehicle_config['color'] == 'yellow':
                vehicle_bp.set_attribute('color', '255, 255, 0')
            elif vehicle_config['color'] == 'cyan':
                vehicle_bp.set_attribute('color', '0, 255, 255')
            else:
                pass
                # vehicle_bp.set_attribute('color', '')
                # raise ValueError("The color is not supported.")
            
            vehicle = self.world.spawn_actor(vehicle_bp, spawn_transform)

            if vehicle_config['autopilot']:
                vehicle.set_autopilot(True, 8000)
                if vehicle_config['auto_lane_change']:
                    tm.auto_lane_change(vehicle,True)
                else:
                    tm.auto_lane_change(vehicle,False)

                tm.ignore_lights_percentage(vehicle,vehicle_config['ignore_lights_percentage'])
                tm.ignore_signs_percentage(vehicle,vehicle_config['ignore_signs_percentage'])
                tm.ignore_vehicles_percentage(vehicle,vehicle_config['ignore_vehicles_percentage'])
                tm.distance_to_leading_vehicle(vehicle,vehicle_config['distance_to_leading_vehicle'])
                tm.vehicle_percentage_speed_difference(vehicle,vehicle_config['speed_perc'])
            else:
                raise ValueError("This is in Traffic manager. The agent control is not implemented.") 
            
            bg_list.append(vehicle)
        
        return bg_list

    def generate_points_for_ped(self, ped_group, number, threshold=1):
        """
        Generate random points in a given square area with minimum distance > 0.5 between any two points
        
        Parameters:
        xmin, xmax: range of x coordinates
        ymin, ymax: range of y coordinates
        number: number of points to generate
        
        Returns:
        points: 2D array, each row is a point's (x,y) coordinates
        """
        random.seed(self.simulation_config['seed'])
        # Check validity of input
        spawn_x_s = ped_group['spawn_position_s'][0]
        spawn_x_e = ped_group['spawn_position_e'][0]
        spawn_y_s = ped_group['spawn_position_s'][1]
        spawn_y_e = ped_group['spawn_position_e'][1]

        xmax = max(spawn_x_s, spawn_x_e)
        xmin = min(spawn_x_s, spawn_x_e)
        ymax = max(spawn_y_s, spawn_y_e)
        ymin = min(spawn_y_s, spawn_y_e)
        # Calculate width and height of the area
        width = xmax - xmin
        height = ymax - ymin
        
        # Calculate theoretical maximum number of points that can fit
        # Assuming uniform distribution, each point occupies π*(0.5/2)^2 area
        max_points = int((width * height) / (math.pi * (0.25)))
        
        # Adjust requested number of points
        number = min(number, max_points)
        
        # Store generated points
        points = []
        
        # Limit on number of attempts to generate points
        max_attempts = 100
        
        # Try to generate points
        attempts = 0
        while len(points) < number and attempts < max_attempts:
            # Generate random point
            x = random.uniform(xmin, xmax)
            y = random.uniform(ymin, ymax)
            
            # Check if distance to all existing points is > 0.5
            valid = True
            for point in points:
                if math.sqrt((x - point[0])**2 + (y - point[1])**2) <= threshold:
                    valid = False
                    break
            
            if valid:
                points.append([x, y])
            
            attempts += 1
        
        return points

    def spawn_pedestrian_by_range(self, tm, traffic_config, bg_list):
        random.seed(self.simulation_config['seed'])

        blueprint_library = self.world.get_blueprint_library()
        ped_bp_list = ped_blueprint_filter(blueprint_library,
                                           self.carla_version)
        
        ped_ranges = traffic_config['ped_range']

        for ped_group in ped_ranges:
            print("ped_group:",ped_group)
            number_min = ped_group['number_min']
            number_max = ped_group['number_max']
            number = random.randint(number_min, number_max)
            
            ped_random_loc = self.generate_points_for_ped(ped_group, number)
            for i in range(len(ped_random_loc)):
                # randomly choose a pedestrian model from 0 - 14 based on model index
                # for example, if the model index is 0, randomly choose around 0 
                # from 0 to 4
                model_index = ped_group['model_index'] + random.randint(-3, 3)
                if model_index < 0:
                    model_index = 0
                elif model_index >= 14:
                    model_index = 14
                ped_bp = ped_bp_list[model_index]

                # randomly choose a spawn position based on ped_group['spawn_position'] and ped_group['spaw_dev']
                spawn_x = ped_random_loc[i][0]
                spawn_y = ped_random_loc[i][1]
                print("spawn_x:",spawn_x)
                print("spawn_y:",spawn_y)

                destination_x = ped_group['destination'][0] + random.randint(-ped_group['dest_dev'], ped_group['dest_dev'])
                destination_y = ped_group['destination'][1] + random.randint(-ped_group['dest_dev'], ped_group['dest_dev'])

                ped_speed = ped_group['speed'] + random.uniform(-ped_group['speed_dev'], ped_group['speed_dev'])

                spawn_location = carla.Location(x=spawn_x,
                                   y=spawn_y,
                                   z=ped_group['spawn_position_s'][2])
                spawn_rotation = carla.Rotation(
                        pitch=ped_group['spawn_position_s'][5],
                        yaw=ped_group['spawn_position_s'][4],
                        roll=ped_group['spawn_position_s'][3])
                
                spawn_transform = carla.Transform(spawn_location,spawn_rotation)

                end_location =  carla.Location(x=destination_x,
                                   y=destination_y,
                                   z=ped_group['destination'][2])
                end_rotation =  carla.Rotation(
                        pitch=ped_group['destination'][5],
                        yaw=ped_group['destination'][4],
                        roll=ped_group['destination'][3])

                end_transform = carla.Transform(end_location,end_rotation)
                
                ped = self.world.spawn_actor(ped_bp, spawn_transform)
                self.world.tick()

                if ped_group['ai_control']:
                    controller_bp = self.world.get_blueprint_library().find('controller.ai.walker')
                    # self.world.wait_for_tick()
                    ai_controller = self.world.spawn_actor(controller_bp, carla.Transform(), ped)
                    self.world.tick()
                    # make it run
                    ai_controller.start()  
                    
                    # The following two lines of code need to behind the start() function
                    ai_controller.go_to_location(end_transform.location)
                    ai_controller.set_max_speed(ped_speed)  # Set the maximum speed
                    self.world.tick()
                else:
                    # this is ok
                    walker_control = carla.WalkerControl()
                    walker_control.speed = ped_speed

                    direction = get_walker_direction(spawn_location,end_location)
                    walker_control.direction = direction
                    # make it run 
                    ped.apply_control(walker_control)
                    # self.world.wait_for_tick()
                    
                bg_list.append(ped)
        return bg_list
                        
    def spawn_pedestrian_by_list(self, tm, traffic_config, bg_list):
        blueprint_library = self.world.get_blueprint_library()
        ped_bp_list = ped_blueprint_filter(blueprint_library,
                                           self.carla_version)
        
        # TODO: need to test if there is no actor in pedestrain list
        ai_walker_list = []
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
            
            print("end_transform.location:",end_transform.location)
            
            ped_bp = ped_bp_list[ped_config['model_index']]            
            ped = self.world.spawn_actor(ped_bp, spawn_transform)
            self.world.tick()
            # # TODO: need to add control to this.
            if ped_config['ai_control']:
                controller_bp = self.world.get_blueprint_library().find('controller.ai.walker')
                # self.world.wait_for_tick()
                ai_controller = self.world.spawn_actor(controller_bp, carla.Transform(), ped)
                self.world.tick()
                # make it run
                ai_controller.start()  
                
                # The following two lines of code need to behind the start() function
                ai_controller.go_to_location(end_transform.location)
                # !!! this is problematic and may influece the behavior of vehicle. 666 
                ai_controller.set_max_speed(ped_config['speed'])  # Set the maximum speed
                self.world.tick()
                # # self.world.wait_for_tick()
                # bg_list.append(ai_controller)
                # ai_walker_list.append(ai_controller)
            else:
                # this is ok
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
                # self.world.wait_for_tick()
                
            bg_list.append(ped)

        return bg_list
        
    def spawn_vehicles_by_list(self, tm, traffic_config, bg_list):
        """
        Spawn the traffic vehicles by the given list.

        Parameters
        ----------
        tm : carla.TrafficManager
            Traffic manager.

        traffic_config : dict
            Background traffic configuration.

        bg_list : list
            The list contains all background traffic.

        Returns
        -------
        bg_list : list
            Update traffic list.
        """

        blueprint_library = self.world.get_blueprint_library()

        ego_vehicle_random_list = car_blueprint_filter(blueprint_library,
                                                       self.carla_version)
        # if not random select, we always choose lincoln.mkz with green color
        default_model = 'vehicle.lincoln.mkz2017' \
            if self.carla_version == '0.9.11' else 'vehicle.lincoln.mkz_2017'
        ego_vehicle_bp = blueprint_library.find(default_model)

        for i, vehicle_config in enumerate(traffic_config['vehicle_list']):
            spawn_transform = carla.Transform(
                carla.Location(
                    x=vehicle_config['spawn_position'][0],
                    y=vehicle_config['spawn_position'][1],
                    z=vehicle_config['spawn_position'][2]),
                carla.Rotation(
                    pitch=vehicle_config['spawn_position'][5],
                    yaw=vehicle_config['spawn_position'][4],
                    roll=vehicle_config['spawn_position'][3]))

            if not traffic_config['random']:
                ego_vehicle_bp.set_attribute('color', '0, 255, 0')

            else:
                ego_vehicle_bp = random.choice(ego_vehicle_random_list)

                color = random.choice(
                    ego_vehicle_bp.get_attribute('color').recommended_values)
                ego_vehicle_bp.set_attribute('color', color)

            vehicle = self.world.spawn_actor(ego_vehicle_bp, spawn_transform)
            vehicle.set_autopilot(True, 8000)

            if 'vehicle_speed_perc' in vehicle_config:
                tm.vehicle_percentage_speed_difference(
                    vehicle, vehicle_config['vehicle_speed_perc'])
            tm.auto_lane_change(vehicle, traffic_config['auto_lane_change'])

            bg_list.append(vehicle)

        return bg_list
        
    def spawn_vehicle_by_range(self, tm, traffic_config, bg_list):
        """
        Spawn the traffic vehicles by the given range.

        Parameters
        ----------
        tm : carla.TrafficManager
            Traffic manager.

        traffic_config : dict
            Background traffic configuration.

        bg_list : list
            The list contains all background traffic.

        Returns
        -------
        bg_list : list
            Update traffic list.
        """
        # random.seed(123)
        random.seed(self.simulation_config['seed'])
        
        # np.random.seed(123)

        blueprint_library = self.world.get_blueprint_library()

        # Get filtered blueprints
        car_blueprints = car_blueprint_filter(blueprint_library, self.carla_version)
        van_blueprints = van_blueprint_filter(blueprint_library, self.carla_version)
        truck_blueprints = truck_blueprint_filter(blueprint_library, self.carla_version)
        cyclist_blueprints = cyclist_blueprint_filter(blueprint_library, self.carla_version)

        ego_vehicle_random_list = car_blueprint_filter(blueprint_library,
                                                       self.carla_version)
        # if not random select, we always choose lincoln.mkz with green color
        default_model = 'vehicle.lincoln.mkz2017' \
            if self.carla_version == '0.9.11' else 'vehicle.lincoln.mkz_2017'
        ego_vehicle_bp = blueprint_library.find(default_model)

        spawn_ranges = traffic_config['range']
        spawn_set = set()
        spawn_num = 0

        for spawn_range in spawn_ranges:
            spawn_num += spawn_range[6]
            x_min, x_max, y_min, y_max = \
                math.floor(spawn_range[0]), math.ceil(spawn_range[1]), \
                math.floor(spawn_range[2]), math.ceil(spawn_range[3])

            for x in range(x_min, x_max, int(spawn_range[4])):
                for y in range(y_min, y_max, int(spawn_range[5])):
                    location = carla.Location(x=x, y=y, z=0.3)
                    way_point = self.carla_map.get_waypoint(location).transform

                    spawn_set.add((way_point.location.x,
                                   way_point.location.y,
                                   way_point.location.z,
                                   way_point.rotation.roll,
                                   way_point.rotation.yaw,
                                   way_point.rotation.pitch))
        count = 0
        spawn_list = list(spawn_set)
        print("\033[91m Spawn number: {}.\033[0m".format(spawn_num))
        print("\033[91m Spawn list number: {}.\033[0m".format(len(spawn_list)))
        # Shuffle with controlled randomness
        random.shuffle(spawn_list)

        while count < spawn_num:
            if len(spawn_list) == 0:
                break

            coordinates = spawn_list[0]
            spawn_list.pop(0)

            spawn_transform = carla.Transform(carla.Location(x=coordinates[0],
                                                             y=coordinates[1],
                                                             z=coordinates[
                                                                   2] + 0.3),
                                              carla.Rotation(
                                                  roll=coordinates[3],
                                                  yaw=coordinates[4],
                                                  pitch=coordinates[5]))


            if not traffic_config['random']:
                ego_vehicle_bp.set_attribute('color', '0, 255, 0')

            else:
                # ego_vehicle_bp = random.choice(ego_vehicle_random_list)
                # Randomly select blueprint type based on the specified ratio
                # vehicle_type = random.choices(
                #     ['car', 'van', 'truck', 'cyclist'], 
                #     weights=[64, 10, 15, 10], 
                #     k=1
                # )[0]

                vehicle_type = 'car'

                if vehicle_type == 'car':
                    ego_vehicle_bp = random.choice(car_blueprints)
                elif vehicle_type == 'van':
                    ego_vehicle_bp = random.choice(van_blueprints)
                elif vehicle_type == 'truck':
                    ego_vehicle_bp = random.choice(truck_blueprints)
                else:
                    ego_vehicle_bp = random.choice(cyclist_blueprints)

                if ego_vehicle_bp.has_attribute('color'):
                    color = random.choice(ego_vehicle_bp.get_attribute('color').recommended_values)
                    ego_vehicle_bp.set_attribute('color', color)

            vehicle = \
                self.world.try_spawn_actor(ego_vehicle_bp, spawn_transform)

            if not vehicle:
                continue

            vehicle.set_autopilot(True, 8000)
            tm.auto_lane_change(vehicle, traffic_config['auto_lane_change'])

            if 'ignore_lights_percentage' in traffic_config:
                tm.ignore_lights_percentage(vehicle,
                                            traffic_config[
                                                'ignore_lights_percentage'])

            # each vehicle have slight different speed
            tm.vehicle_percentage_speed_difference(
                vehicle,
                traffic_config['global_speed_perc'] + random.randint(-35, 80))

            bg_list.append(vehicle)
            count += 1

        return bg_list

    def create_bg_traffic(self):
        print('[Start] Spawning CARLA traffic flow.')
        traffic_config = self.scenario_params['traffic_manager']
        tm = self.client.get_trafficmanager()

        tm.set_synchronous_mode(traffic_config['sync_mode'])
        tm.set_osm_mode(traffic_config['set_osm_mode'])

        bg_list = []
        print("traffic_config['spawn_type']:",traffic_config['spawn_type'])
        
        if traffic_config['spawn_type'] == 'list':
            if traffic_config['veh_list']:
                bg_list = self.spawn_adv_vehicles_by_list(tm, traffic_config, bg_list)
            else:
                print("no vehicle list is specified.")
            if traffic_config['ped_list']:
                if isinstance(traffic_config['ped_list'], list):
                    bg_list = self.spawn_pedestrian_by_list(tm, traffic_config, bg_list)
                # print("traffic_config['ped_list']:",my_traffic_config['ped_list'])
            else:
                print("no pedestrian list is specified.")
        elif traffic_config['spawn_type'] == 'range':
            if traffic_config['range']:
                bg_list = self.spawn_vehicle_by_range(tm, traffic_config, bg_list)
            else:
                print("no vehicle range is specified.")
            if traffic_config['ped_range']:
                bg_list = self.spawn_pedestrian_by_range(tm, traffic_config, bg_list)
            else:
                print("no pedestrian range is specified.")
            # if isinstance(traffic_config['ped_list'], list):
            #     bg_list = self.spawn_pedestrian_by_list(tm, traffic_config, bg_list)
        elif traffic_config['spawn_type'] == 'mixed': # ! Dangerous to use mixed
            bg_list = self.spawn_vehicle_by_range(tm, traffic_config, bg_list)
            bg_list = self.spawn_adv_vehicles_by_list(tm, traffic_config, bg_list)
            bg_list = self.spawn_pedestrian_by_range(tm, traffic_config, bg_list)
            if isinstance(traffic_config['ped_list'], list):
                bg_list = self.spawn_pedestrian_by_list(tm, traffic_config, bg_list)
        else:
            raise ValueError("The spawn type is not supported.")
        
        print('[Done] CARLA traffic flow generated.')
        return tm, bg_list

    def create_traffic_carla(self):
        """
        Create traffic flow.

        Returns
        -------
        tm : carla.traffic_manager
            Carla traffic manager.

        bg_list : list
            The list that contains all the background traffic vehicles.
        """
        print('Spawning CARLA traffic flow.')
        traffic_config = self.scenario_params['carla_traffic_manager']
        my_traffic_config = self.scenario_params['traffic_manager']
        tm = self.client.get_trafficmanager()

        tm.set_global_distance_to_leading_vehicle(
            traffic_config['global_distance'])
        tm.set_synchronous_mode(traffic_config['sync_mode'])
        tm.set_osm_mode(traffic_config['set_osm_mode'])
        tm.global_percentage_speed_difference(
            traffic_config['global_speed_perc'])

        bg_list = []

        if isinstance(traffic_config['vehicle_list'], list):
            bg_list = self.spawn_vehicles_by_list(tm,
                                                  traffic_config,
                                                  bg_list)

        else:
            bg_list = self.spawn_vehicle_by_range(tm, traffic_config, bg_list)
        
        if isinstance(my_traffic_config['ped_list'], list):
            bg_list = self.spawn_pedestrian_by_list(tm, my_traffic_config, bg_list)
            # print("traffic_config['ped_list']:",my_traffic_config['ped_list'])

        print('CARLA traffic flow generated.')
        return tm, bg_list

    def tick(self):
        """
        Tick the server.
        """
        self.world.tick()
        self.count +=1

    def destroyActors(self):
        """
        Destroy all actors in the world.
        """

        actor_list = self.world.get_actors()
        for actor in actor_list:
            actor.destroy()

    def close(self):
        """
        Simulation close.
        """
        # restore to origin setting
        self.world.apply_settings(self.origin_settings)