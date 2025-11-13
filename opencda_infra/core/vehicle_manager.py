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
from opencda_infra.core.actuation.control_manager import ControlManager
from opencda_infra.utils.data_dumper import DataDumper

class VehicleManager(object):
    def __init__(self,
                 vehicle,
                 config_yaml,
                 application,
                 carla_map,
                 cav_world,
                 traffic_manager,
                 save_time='',
                 data_dumping=False):
        
        # an unique uuid for this vehicle
        self.vid = str(uuid.uuid1())
        self.vehicle = vehicle
        self.carla_map = carla_map
        self.data_dump = data_dumping

        # retrieve the configure for different modules
        v2x_config = config_yaml['v2x']
        sensor_config = config_yaml['sensor']
        sensing_config = config_yaml['sensing']
        map_config = config_yaml['map_manager']
        behavior_config = config_yaml['behavior']
        control_config = config_yaml['controller']

        # sensor manager
        self.sensor_manager = SensorManager(self.carla_world,sensor_config,
                                            attached_object=vehicle)
        
        # control module
        self.control_manager = ControlManager(control_config, traffic_manager, vehicle)

        if self.data_dump:
            self.data_dumper = DataDumper(
                config_yaml,
                self.sensor_manager,
                self.vid,
                save_time,
                application
            )
            self.count = self.data_dumper.count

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
    
