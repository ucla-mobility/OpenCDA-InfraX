# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import math
import carla
import uuid

from opencda_infra.core.sensor_manager import SensorManager
from opencda_infra.core.sensing.localization.localization_manager import LocalizationManager
from opencda_infra.core.actuation.control_manager import ControlManager
from opencda_infra.core.common.data_dumper import DataDumper
from opencda_infra.core.common.data_dumper_opv2v import DataDumper_OPV2V
from opencda_infra.core.common.data_dumper_v2xset import DataDumper_V2XSET

class VehicleManager(object):
    def __init__(self,
                 vehicle,
                 carla_param,
                 config_yaml,
                 application,
                 carla_map,
                 carla_world,
                 cav_world,
                 traffic_manager,
                 save_time='',
                 data_dump=False):
        
        # an unique uuid for this vehicle
        self.vid = str(uuid.uuid1())
        self.vehicle = vehicle
        self.carla_map = carla_map
        self.data_dump = data_dump
        self.carla_world = carla_world
        self.cav_world = cav_world

        # retrieve the configure for different modules
        v2x_config = config_yaml['v2x']
        sensor_config = config_yaml['sensors']
        sensing_config = config_yaml['sensing']
        map_config = config_yaml['map_manager']
        behavior_config = config_yaml['behavior']
        localization_config = sensing_config['localization']
        control_config = config_yaml['controller']
        actor_id = config_yaml['id']

        dataset_format = carla_param['dataset'] if 'dataset' in carla_param else 'infra-set'

        # sensor manager
        self.sensor_manager = SensorManager(self.carla_world,sensor_config,
                                            attached_object=vehicle, actor_id=actor_id)

        print('created sensor manager')
        
        # localization manager
        self.localization_manager = LocalizationManager(localization_config, vehicle)

        print("created Localization Manager")
        
        # control module
        self.control_manager = ControlManager(control_config, traffic_manager, vehicle)

        print("veh self.data_dump:",self.data_dump)
        
        
        if self.data_dump:
            print("vehicle data dumper initialization")    
            self.data_dumper = DataDumper_V2XSET(
                carla_param,
                self.sensor_manager,
                actor_id
            )
        else:
            self.data_dumper = None
            # self.count = self.data_dumper.count

    def update_info(self):
        """
        Update the vehicle's information and sensor data.

        Returns:
            None
        """
        if self.carla_world.get_settings().synchronous_mode:
            self.carla_world.tick()
            print("vehicle manager update info")
            # localization
            self.localization_manager.localize()
            ego_pos = self.localization_manager.get_ego_pose()
            ego_speed = self.localization_manager.get_ego_speed()

            # sensor manager
            print("ego_pos:",ego_pos)
            objects = self.sensor_manager.detect(ego_pos)
            self.control_manager.update_info(ego_pos, ego_speed)

    def run_step(self):

        if self.carla_world.get_settings().synchronous_mode:
            self.carla_world.tick()
        # if self.data_dump:
        #     self.sensor_manager.synchronize_sensors() 

        if self.data_dump:
            print("vehilce data dumper")
            self.data_dumper.run_count()
            self.data_dumper.run_step_cam(self.sensor_manager)
            self.data_dumper.run_step_lidar(self.sensor_manager)
            self.data_dumper.run_step_radar(self.sensor_manager)
            self.data_dumper.run_step_yaml(self.sensor_manager,self.localization_manager)
            # self.count = self.data_dumper.count

        # This line of code is just for auto control right now. 
        control = self.control_manager.run_step(None,None,self.control_manager.control_type)

        return control
    
    def post_process_data_dump(self):
        if self.data_dump:
            self.data_dumper.post_process()

    def destroy(self):
        """
        Destroy the vehicle and its associated sensors.

        Returns:
            None
        """
        self.post_process_data_dump()
        self.sensor_manager.destroy()
        self.vehicle.destroy()

    @staticmethod
    def update_vehicle_lights(vehicle,weather_param,speed_threshold=0.5):
        """
        Update the vehicle's light state based on the current speed and weather conditions.

        Args:
            vehicle (carla.Vehicle): The vehicle whose lights need to be updated.
            weather (carla.WeatherParameters): The current weather conditions.
            speed_threshold (float, optional): The speed threshold to determine light state. Defaults to 0.5.

        Returns:
            None
        """
        velocity = vehicle.get_velocity()
        speed = math.sqrt(velocity.x**2 + velocity.y**2 + velocity.z**2)

        lights = VehicleManager.light_state_decision(speed,weather_param,speed_threshold)
        vehicle.set_light_state(carla.VehicleLightState(lights))
            
    @staticmethod
    def light_state_decision(speed,weather,speed_threshold):
        """
        The listed are all the possible light states for a vehicle in CARLA.
        lights = carla.VehicleLightState.NONE
        lights = carla.VehicleLightState.Position
        lights = carla.VehicleLightState.LowBeam
        lights = carla.VehicleLightState.HighBeam
        lights = carla.VehicleLightState.Brake
        lights = carla.VehicleLightState.Fog
        lights = carla.VehicleLightState.LeftBlinker
        lights = carla.VehicleLightState.RightBlinker
        lights = carla.VehicleLightState.Reverse
        lights = carla.VehicleLightState.Interior
        lights = carla.VehicleLightState.All
        """

        # weather is in the day time condition
        if weather.sun_altitude_angle >= 15.0 and weather.sun_altitude_angle <= 165.0:
            if speed > speed_threshold:
                lights = (carla.VehicleLightState.Position) 
                          
            else: # stop at the same position 
                lights = (carla.VehicleLightState.Position | 
                          carla.VehicleLightState.Brake )
                
        if weather.sun_altitude_angle > 165.0 and  weather.sun_altitude_angle < 180.0:
            if speed > speed_threshold:
                lights = (carla.VehicleLightState.Position | 
                          carla.VehicleLightState.LowBeam) 
            else:
                lights = (carla.VehicleLightState.Position | 
                          carla.VehicleLightState.LowBeam | 
                          carla.VehicleLightState.Brake)
        
        if weather.sun_altitude_angle > 0.0 and weather.sun_altitude_angle < 15.0:
            if speed > speed_threshold:
                lights = (carla.VehicleLightState.Position | 
                          carla.VehicleLightState.LowBeam) 
            else:
                lights = (carla.VehicleLightState.Position | 
                          carla.VehicleLightState.LowBeam | 
                          carla.VehicleLightState.Brake)
                
        if weather.sun_altitude_angle <= 0 or weather.sun_altitude_angle >= 180.0:
            if speed > speed_threshold:
                lights = (carla.VehicleLightState.Position | 
                          carla.VehicleLightState.HighBeam)
            else:
                lights = (carla.VehicleLightState.Position | 
                          carla.VehicleLightState.HighBeam | 
                          carla.VehicleLightState.Brake)
    
        return lights
    
