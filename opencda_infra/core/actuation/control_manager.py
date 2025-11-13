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
        self.control_type = control_config['type']
        self.veh_agent = veh_agent
        
    def update_info(self,ego_pos, ego_speed):
        """
        Update the control information.
        """
        # This is no necessary for now
        if self.control_type == 'tm':
            # Update the traffic manager control information
            pass

    def run_step(self,target_speed=None, waypoint=None,control_type = None):
        """
        Run the control step.
        """
        if control_type is None and target_speed is None and waypoint is None:
            raise ValueError("target_speed/waypoint/control_type is None.")
        
        if control_type == 'tm':
            control_command = self.carla_traffic_manager_control(self.tm, self.veh_agent, self.control_config) 
            # example control_command:
            # VehicleControl(throttle=0.850000, steer=-0.103562, brake=0.000000, 
            # hand_brake=False, reverse=False, manual_gear_shift=False, gear=0) 
        else:
            raise NotImplementedError("Control type not implemented.")    

        return control_command  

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

        return vehicle.get_control()