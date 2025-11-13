# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import yaml
import glob
import carla
import time
import math
import os
import sys
from opencda_infra.utils.yaml_utils import load_yaml
carla_root = '/home/zzl/zzl/carla/CARLA_0.9.12'  # 👈 你需要改这里
sys.path.append(os.path.join(carla_root, 'PythonAPI'))
sys.path.append(os.path.join(carla_root, 'PythonAPI/carla'))
sys.path.append(os.path.join(carla_root, 'PythonAPI/agents'))

from agents.navigation.behavior_agent import BehaviorAgent


# def load_yaml_files(folder_path):
#     return sorted(glob.glob(os.path.join(folder_path, '*.yaml')))

# def get_transform(car_data):
#     center = car_data['center']
#     location_raw = car_data['location']
#     x, y, z = location_raw
#     z += center[2]  # 把中心高度加上去  # Set z to the center height + car_data['location'][2]

#     location = carla.Location(x, y, z)
    
#     pitch, yaw, roll = car_data['angle']
#     return carla.Transform(
#         location,
#         carla.Rotation(
#             pitch=pitch,
#             yaw=yaw,
#             roll=roll
#         )
#     )

# def main():
#     client = carla.Client('localhost', 2000)
#     client.set_timeout(5.0)
#     world = client.get_world()
#     new_settings = world.get_settings()
#     new_settings.synchronous_mode = True
#     new_settings.fixed_delta_seconds = 0.1
#     blueprint_library = world.get_blueprint_library()

#     folder = './data_dumping/fourway_town10_dense_test_offline/-1' 
#     yaml_files = load_yaml_files(folder)

#     print(yaml_files)
    

#     id_to_actor = {}

#     try:
#         for yaml_file in yaml_files:
#             print(f"Processing frame: {yaml_file}")
#             with open(yaml_file, 'r') as f:
#                 data = yaml.safe_load(f)

#             if 'cars' not in data:
#                 print("No 'cars' section found.")
#                 continue

#             car_data_dict = data['cars']

#             current_ids = set(car_data_dict.keys())

#             # update or spawn each vehicle
#             for car_id, car_data in car_data_dict.items():
#                 transform = get_transform(car_data)

#                 if car_id in id_to_actor:
#                     actor = id_to_actor[car_id]
#                     if actor.is_alive:
#                         actor.set_transform(transform)
#                 else:
#                     blueprint = blueprint_library.find(car_data['name'])
#                     if not blueprint:
#                         print(f"Blueprint {car_data['name']} not found.")
#                         continue
#                     actor = world.try_spawn_actor(blueprint, transform)
#                     if actor:
#                         id_to_actor[car_id] = actor
#                         print(f"Spawned new actor for ID: {car_id}")
#                     else:
#                         print(f"Failed to spawn actor for ID: {car_id}")

#             time.sleep(0.5)  # adjust based on actual frame rate

#     finally:
#         print("Cleaning up actors")
#         for actor in id_to_actor.values():
#             if actor.is_alive:
#                 actor.destroy()


# def compute_control(actor, target_transform):
#     """
#     根据 actor 当前状态和目标 transform 计算控制量，此处采用简单比例控制方法：
#       - 根据当前 actor 与目标点的位置误差计算所需的方向（steer）。
#       - 当距离较远时给 throttle，否则施加刹车。
#     """
#     current_transform = actor.get_transform()
#     current_location = current_transform.location
#     target_location = target_transform.location

#     # 计算从当前actor位置到目标位置的误差向量
#     dx = target_location.x - current_location.x
#     dy = target_location.y - current_location.y
#     distance = math.sqrt(dx ** 2 + dy ** 2)

#     # 根据当前位置和目标位置计算期望前进角度（角度单位为度）
#     desired_angle = math.degrees(math.atan2(dy, dx))
#     current_yaw = current_transform.rotation.yaw
#     error_angle = desired_angle - current_yaw
#     # 将误差归一化到 [-180, 180]
#     error_angle = (error_angle + 180) % 360 - 180

#     # 简单比例控制计算 steer，假设当角度误差 45 度时，steer=1 或 -1
#     steer = max(-1.0, min(1.0, error_angle / 45.0))
    
#     # 根据与目标的距离决定油门和刹车：距离大于 2 米时使用油门，否则刹车
#     if distance > 2.0:
#         throttle = 0.5
#         brake = 0.0
#     else:
#         throttle = 0.0
#         brake = 1.0

#     control = carla.VehicleControl(throttle=throttle, steer=steer, brake=brake)
#     return control

# def main2():
#     client = carla.Client('localhost', 2000)
#     client.set_timeout(5.0)
#     world = client.get_world()

#     # 设置为同步模式并固定步长
#     settings = world.get_settings()
#     settings.synchronous_mode = True
#     settings.fixed_delta_seconds = 0.1
#     world.apply_settings(settings)

#     blueprint_library = world.get_blueprint_library()

#     folder = './data_dumping/fourway_town10_dense_test_offline/-1'
#     yaml_files = load_yaml_files(folder)
#     print("加载的yaml文件：", yaml_files)

#     # 用于保存 car id 到 actor 的映射
#     id_to_actor = {}

#     # 获取当前地图，用于通过位置查找最近的 waypoint
#     carla_map = world.get_map()

#     try:
#         # 遍历每个 yaml 帧数据
#         for yaml_file in yaml_files:
#             print(f"Processing frame: {yaml_file}")
#             with open(yaml_file, 'r') as f:
#                 data = yaml.safe_load(f)

#             if 'cars' not in data:
#                 print("未在数据中找到 'cars' 部分。")
#                 continue

#             car_data_dict = data['cars']

#             # 遍历每个车辆数据
#             for car_id, car_data in car_data_dict.items():
#                 # 从 yaml 数据计算出目标 transform
#                 target_transform = get_transform(car_data)
#                 # 根据目标位置找到最近的道路上的 waypoint
#                 # project_to_road=True 表示尽量把投影到路面上，lane_type 设为驾驶车道
#                 waypoint = carla_map.get_waypoint(
#                     target_transform.location,
#                     project_to_road=True,
#                     lane_type=carla.LaneType.Driving
#                 )
#                 if waypoint is not None:
#                     target_waypoint_transform = waypoint.transform
#                 else:
#                     # 如果找不到，则直接使用 yaml 给定的 transform
#                     target_waypoint_transform = target_transform

#                 # 如果该车辆 id 不在映射中，则第一次出现，需要 spawn 车辆
#                 if car_id not in id_to_actor:
#                     blueprint = blueprint_library.find(car_data['name'])
#                     if not blueprint:
#                         print(f"Blueprint {car_data['name']} 不存在。")
#                         continue
#                     # 使用 waypoint 位置进行 spawn，以便车辆初始状态就在道路上
#                     actor = world.try_spawn_actor(blueprint, target_waypoint_transform)
#                     if actor:
#                         id_to_actor[car_id] = actor
#                         print(f"Spawned new actor for ID: {car_id}")
#                     else:
#                         print(f"Failed to spawn actor for ID: {car_id}")
#                 else:
#                     actor = id_to_actor[car_id]
#                     if actor.is_alive:
#                         # 根据当前 actor 状态和目标 waypoint 计算并应用控制
#                         control = compute_control(actor, target_waypoint_transform)
#                         actor.apply_control(control)

#             # 进行一次仿真步进
#             world.tick()
#             time.sleep(0.5)  # 根据实际帧率进行调整

#     finally:
#         print("Cleaning up actors")
#         for actor in id_to_actor.values():
#             if actor.is_alive:
#                 actor.destroy()

# def test1():
#     yaml_file = 'data_dumping/fourway_town10_dense/data_protocol.yaml'
#     param = load_yaml(yaml_file)    
#     world_param = param['world']    

def get_control_to_waypoint(vehicle, target_waypoint, throttle=0.3):
    # 当前的位置和朝向
    transform = vehicle.get_transform()
    location = transform.location
    yaw = transform.rotation.yaw  # in degrees

    # 当前车辆朝向的单位向量
    forward_vector = carla.Vector3D(x=math.cos(math.radians(yaw)), y=math.sin(math.radians(yaw)))

    # 到目标 waypoint 的向量
    vec_to_waypoint = target_waypoint.location - location
    vec_to_waypoint = carla.Vector3D(vec_to_waypoint.x, vec_to_waypoint.y, 0.0)

    # 归一化方向
    mag = math.sqrt(vec_to_waypoint.x ** 2 + vec_to_waypoint.y ** 2)
    if mag == 0:
        return carla.VehicleControl(throttle=0.0, steer=0.0, brake=1.0)  # Already there

    vec_to_waypoint = carla.Vector3D(vec_to_waypoint.x / mag, vec_to_waypoint.y / mag, 0.0)

    # 计算转角（与当前方向的夹角）
    dot = forward_vector.x * vec_to_waypoint.x + forward_vector.y * vec_to_waypoint.y
    cross = forward_vector.x * vec_to_waypoint.y - forward_vector.y * vec_to_waypoint.x
    steer_angle = math.atan2(cross, dot)  # in radians

    # steer 值在 [-1.0, 1.0] 之间
    steer = max(-1.0, min(1.0, steer_angle / 0.5))  # 0.5 是一个调节因子，可调

    control = carla.VehicleControl()
    control.throttle = throttle
    control.steer = steer
    control.brake = 0.0

    distance = location.distance(target_waypoint.location)
    if distance < 0.2:
        return carla.VehicleControl(throttle=0.0, steer=0.0, brake=1.0)  # 直接停下来
    
    return control

def load_yaml_files(folder_path):
    """
    加载指定文件夹下所有 yaml 文件，并按文件名排序返回
    """
    return sorted(glob.glob(os.path.join(folder_path, '*.yaml')))

def get_transform(car_data):
    """
    根据 YAML 数据生成车辆目标 transform
      - car_data['center'] 用于调整高度
      - car_data['location'] 给出车辆位置（x, y, z）
      - car_data['angle'] 给出车辆的 (pitch, yaw, roll)
    """
    center = car_data['center']
    location_raw = car_data['location']
    x, y, z = location_raw
    z = 0.0  # 将中心高度加到 z 分量上
    
    location = carla.Location(x, y, z)
    pitch, yaw, roll = car_data['angle']
    rotation = carla.Rotation(pitch=pitch, yaw=yaw, roll=roll)
    
    return carla.Transform(location, rotation)

def get_transform_init(car_data):
    """
    根据 YAML 数据生成车辆目标 transform
      - car_data['center'] 用于调整高度
      - car_data['location'] 给出车辆位置（x, y, z）
      - car_data['angle'] 给出车辆的 (pitch, yaw, roll)
    """
    center = car_data['center']
    location_raw = car_data['location']
    x, y, z = location_raw
    z += center[2]  # 将中心高度加到 z 分量上
    
    location = carla.Location(x, y, z)
    pitch, yaw, roll = car_data['angle']
    rotation = carla.Rotation(pitch=pitch, yaw=yaw, roll=roll)
    
    return carla.Transform(location, rotation)

def calculate_steer(actor, target_location):
    """
    简单比例控制器，根据 actor 当前角度与目标位置计算转向值：
      - 获取 actor 当前的位置及航向（yaw）
      - 根据当前和目标位置计算期望航向
      - 误差除以 45，归一化到 [-1, 1] 范围（当误差大于 45 度时取饱和值）
    """
    current_transform = actor.get_transform()
    current_location = current_transform.location
    current_yaw = current_transform.rotation.yaw

    dx = target_location.x - current_location.x
    dy = target_location.y - current_location.y
    desired_yaw = math.degrees(math.atan2(dy, dx))

    error_yaw = desired_yaw - current_yaw
    # 将误差归一化到[-180, 180]
    error_yaw = (error_yaw + 180) % 360 - 180

    # 简单比例控制器：当误差为 45 度时 steer=1.0（或 -1.0）
    steer = max(-1.0, min(1.0, error_yaw / 45.0))
    return steer

def control_vehicle(actor, world):
    """
    通过物理控制车辆沿道路行驶：
      - 获取车辆当前的所在位置和对应的 waypoint
      - 选择下一个 waypoint（例如 2.0 米前方）作为运动目标
      - 利用 calculate_steer 计算转向控制量，然后施加一个固定油门
    """
    current_location = actor.get_location()
    current_waypoint = world.get_map().get_waypoint(current_location)
    
    # 获取下一段道路的 waypoint（如果没有，则直接使用当前 waypoint）
    next_waypoints = current_waypoint.next(2.0)
    if len(next_waypoints) > 0:
        next_waypoint = next_waypoints[0]
    else:
        next_waypoint = current_waypoint
    
    # 根据当前状态和目标位置计算转向控制
    steer = calculate_steer(actor, next_waypoint.transform.location)
    
    control = carla.VehicleControl(throttle=0.5, steer=steer, brake=0.0)
    actor.apply_control(control)

def main():
    client = carla.Client('localhost', 2000)
    client.set_timeout(5.0)
    world = client.get_world()
    
    # 将仿真设置为同步模式并固定步长
    settings = world.get_settings()
    settings.synchronous_mode = True
    settings.fixed_delta_seconds = 0.1
    world.apply_settings(settings)
    
    blueprint_library = world.get_blueprint_library()
    carla_map = world.get_map()

    # folder = './data_dumping/fourway_town10_dense_test_offline/-1'
    folder = './data_dumping/fourway_town10_dense/-1'
    yaml_files = load_yaml_files(folder)
    print("Loaded yaml files:", yaml_files)

    # every 10 frames, keep one yaml file
    # yaml_files = yaml_files[::10]
    
    # 记录每个车辆 id 到 actor 的映射
    id_to_actor = {}
    id_to_agent = {}

    try:
        for yaml_file in yaml_files:
            print(f"Processing frame: {yaml_file}")
            with open(yaml_file, 'r') as f:
                data = yaml.safe_load(f)

            if 'cars' not in data:
                print("No 'cars' section found in this frame.")
                continue

            car_data_dict = data['cars']
            # iterate tuck 
            truck_data_dict = data['trucks']

            # coombine car_data_dict and truck_data_dict
            car_data_dict.update(truck_data_dict)

            for car_id, car_data in car_data_dict.items():
                # 从 YAML 数据计算目标 transform
                target_transform = get_transform(car_data)
                # 将 YAML 指定的位置投影到道路上（尽量保证车辆生成在有效车道内）
                waypoint = carla_map.get_waypoint(
                    target_transform.location,
                    project_to_road=True,
                    lane_type=carla.LaneType.Driving
                )
                print("target_transform:",target_transform)
                print("waypoint:",waypoint)
                if waypoint is not None:
                    target_waypoint_transform = waypoint.transform
                else:
                    target_waypoint_transform = target_transform
                # target_waypoint_transform = target_transform

                # 第一次出现的车辆 id，采用 spawn 方式生成 actor
                if car_id not in id_to_actor:
                    target_transform = get_transform_init(car_data)
                    target_waypoint_transform = target_transform
                    blueprint = blueprint_library.find(car_data['name'])
                    if blueprint is None:
                        print(f"Blueprint {car_data['name']} not found.")
                        continue
                    try:
                        # 注意这里使用 world.spawn_actor（非 try_spawn_actor），若位置冲突会抛异常
                        actor = world.spawn_actor(blueprint, target_waypoint_transform)
                        id_to_actor[car_id] = actor
                        print(f"Spawned new actor for ID: {car_id}")
                    except Exception as e:
                        print(f"Failed to spawn actor for ID: {car_id} with error: {e}")
                        continue
                else:
                    actor = id_to_actor[car_id]
                    if actor.is_alive:
                        # 对于已经生成的 actor，采用物理控制（apply_control）移动，而不是直接设置位置
                        # control_vehicle(actor, world)
                        # write your code here:
                        # for actor.is_alive: use BehaviorAgent to control this actor to move 
                        # 获取目标位置
                        destination_location = target_waypoint_transform.location

                        # 如果这个车辆还没有 agent，就创建一个
                        if car_id not in id_to_agent:
                            agent = BehaviorAgent(actor, behavior='normal')
                            id_to_agent[car_id] = agent
                            print(f"Created BehaviorAgent for ID: {car_id}")
                        else:
                            agent = id_to_agent[car_id]
                        
                        # 设置目标位置（每帧都更新也没问题，agent 会做内部判断）
                        # agent.set_destination(destination_location)

                        # 获取控制指令并应用
                        # control = agent.run_step()
                        # actor.apply_control(control)

                        distance = actor.get_location().distance(destination_location)
                        if distance > 1.0:
                            agent.set_destination(destination_location)
                            control = agent.run_step()
                            actor.apply_control(control)
                        else:
                            # 到达目标，主动刹车
                            control = carla.VehicleControl(throttle=0.0, steer=0.0, brake=1.0)
                            actor.apply_control(control)     

                        # ============= manul control 
                        # control = get_control_to_waypoint(actor, target_waypoint_transform)
                        # actor.apply_control(control)
    
                        # # 判断是否接近目标
                        # dist = actor.get_location().distance(target_waypoint_transform.transform.location)
                        # if dist < 0.1:

            # 推进仿真一帧
            world.tick()
            time.sleep(0.5)  # 根据实际帧率调整

    finally:
        print("Cleaning up actors...")
        for actor in id_to_actor.values():
            if actor.is_alive:
                actor.destroy()
            id_to_agent.clear()

if __name__ == '__main__':
    main()
    # main2()
    # test1()
