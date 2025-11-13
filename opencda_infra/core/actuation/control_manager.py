# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

class ControlManager(object):

    def __init__(self, control_config, tm, veh_agent):

        """
        Control manager for vehicle or infrastructure.

        Parameters
        ----------
        control_config : dict
            The control configuration.
        
        tm : carla.TrafficManager
            The carla traffic manager object.
        """
        self.control_config = control_config
        self.tm = tm
        control_type = control_config['type']

        if control_type == 'tm':
            self.control = self.carla_traffic_manager_control(tm, veh_agent, control_config)
        
    @staticmethod
    def carla_traffic_manager_control(tm, vehicle, vehicle_config):
        """
        Control the vehicle using Carla Traffic Manager.
        """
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
