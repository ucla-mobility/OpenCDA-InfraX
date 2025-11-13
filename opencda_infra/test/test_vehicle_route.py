# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib
import glob
import os
import sys
import random
import carla
import random
import math
import time

import carla
import random
import time
from agents.navigation.global_route_planner import GlobalRoutePlanner

def main2():
    # 连接到 CARLA 服务器
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    
    world = client.get_world()
    
    # 获取 Traffic Manager
    traffic_manager = client.get_trafficmanager()
    traffic_manager.set_synchronous_mode(True)
    
    # 设置同步模式
    settings = world.get_settings()
    settings.synchronous_mode = True
    settings.fixed_delta_seconds = 0.05
    world.apply_settings(settings)
    
    blueprint_library = world.get_blueprint_library()
    
    # 生成车辆
    vehicle_bp = random.choice(blueprint_library.filter('vehicle.*'))
    spawn_point = random.choice(world.get_map().get_spawn_points())
    vehicle = world.spawn_actor(vehicle_bp, spawn_point)
    
    # 设置 Traffic Manager 参数
    vehicle.set_autopilot(True, traffic_manager.get_port())
    traffic_manager.ignore_lights_percentage(vehicle, 0)
    traffic_manager.ignore_signs_percentage(vehicle, 0)
    traffic_manager.ignore_vehicles_percentage(vehicle, 0)
    
    # 定义路线
    map = world.get_map()
    
    # 起始路点
    waypoint = map.get_waypoint(spawn_point.location)
    
    # 生成路线的路点列表
    route = [waypoint]
    for _ in range(50):  # 调整路线中路点的数量
        next_waypoints = waypoint.next(2.0)
        if next_waypoints:
            waypoint = random.choice(next_waypoints)
            route.append(waypoint)
        else:
            break
    
    # 将路点转换为位置列表
    route_locations = [wp.transform.location for wp in route]
    
    # 设置全局路线规划器

    grp = GlobalRoutePlanner(world.get_map(), sampling_resolution=2.0)
    
    # 为车辆创建路线计划
    plan = []
    for i in range(len(route_locations)-1):
        waypoint_list = grp.trace_route(route_locations[i], route_locations[i+1])
        plan += waypoint_list
    
    # 为车辆设置路线
    traffic_manager.set_route(vehicle, [wp[0].transform.location for wp in plan])
    
    try:
        while True:
            world.tick()
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        vehicle.destroy()
        world.apply_settings(world.get_settings())

def main():
    actor_list = []

    try:
        client = carla.Client('localhost', 2000)
        client.set_timeout(10.0)
        world = client.get_world()
        blueprint_library = world.get_blueprint_library()
        vehicle_bp = blueprint_library.filter('*vehicle*')
        spawn_points = world.get_map().get_spawn_points()

        # set synchorinized mode
        original_settings = world.get_settings()
        settings = world.get_settings()
        settings.fixed_delta_seconds = 0.05
        settings.synchronous_mode = True
        world.apply_settings(settings)
        
        traffic_manager = client.get_trafficmanager()
        traffic_manager.set_synchronous_mode(True)
        
        for i in range(10):
            bp = random.choice(vehicle_bp)
            transform = random.choice(spawn_points)
            vehicle = world.try_spawn_actor(bp,transform)
            actor_list.append(vehicle)


        tm_port = traffic_manager.get_port()
        for vehicle in actor_list:
            vehicle.set_autopilot(True, tm_port)
            traffic_manager.auto_lane_change(vehicle, False)


        danger_car = actor_list[0]
        traffic_manager.ignore_lights_percentage(danger_car,100)
        traffic_manager.ignore_signs_percentage(danger_car,100)
        traffic_manager.ignore_vehicles_percentage(danger_car,100)
        traffic_manager.distance_to_leading_vehicle(danger_car,0)
        traffic_manager.vehicle_percentage_speed_difference(danger_car,-20) # drive 20% faster than the current speed limit:
        traffic_manager.auto_lane_change(danger_car, True)


        while(True):
            world.tick()
            spectator = world.get_spectator()
            transform = danger_car.get_transform()
            spectator.set_transform(carla.Transform(transform.location + carla.Location(z=50),
                                                    carla.Rotation(pitch=-90)))

    finally:
        world.apply_settings(original_settings)
        print('destroying actors')
        actor_list = world.get_actors()
        vehicle_list = list(actor_list.filter('vehicle.*'))
        client.apply_batch([carla.command.DestroyActor(x) for x in vehicle_list])


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(' - Exited by user.')

