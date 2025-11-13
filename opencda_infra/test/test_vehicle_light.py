# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import time
import math
from opencda_infra.core.vehicle_manager import VehicleManager
from opencda_infra.utils.weather_manager import WeatherManager

def spawn_vehicle_with_lights_and_night_weather():
    # Connect to CARLA server
    client = carla.Client("localhost", 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    
    # Set night weather
    night_weather = carla.WeatherParameters(
        cloudiness=0.0,
        precipitation=0.0,
        sun_altitude_angle=-90.0,
        fog_density=0.0,
        fog_distance=0.0,
        wetness=0.0
    )
    world.set_weather(night_weather)
    
    # Move spectator to a specified location
    spectator = world.get_spectator()
    spectator_transform = carla.Transform(
        carla.Location(x=-69.897507, y=25.723007, z=4.849240),
        carla.Rotation(pitch=-40.583885, yaw=-0.395325, roll=0.000021)
    )
    spectator.set_transform(spectator_transform)
    
    # Wait for 10 seconds before spawning the vehicle
    print("Waiting for 10 seconds before spawning the vehicle...")
    time.sleep(3)
    
    # Get blueprint library and choose a vehicle blueprint (Tesla Model3 in this case)
    blueprint_library = world.get_blueprint_library()
    vehicle_bp = blueprint_library.find('vehicle.tesla.model3')
    
    # Choose a spawn point
    spawn_points = world.get_map().get_spawn_points()
    spawn_point = spawn_points[0] if spawn_points else carla.Transform()

    # Spawn the vehicle
    vehicle = world.spawn_actor(vehicle_bp, spawn_point)

    # Automatically turn on all vehicle lights
    # vehicle.set_light_state(carla.VehicleLightState.All)

    # lights = carla.VehicleLightState.Position | carla.VehicleLightState.LowBeam
    # vehicle.set_light_state(carla.VehicleLightState(lights))

    lights = (carla.VehicleLightState.Position | 
            carla.VehicleLightState.LowBeam | 
            carla.VehicleLightState.Interior | 
            carla.VehicleLightState.LeftBlinker | 
            carla.VehicleLightState.Brake)
    # lights = carla.VehicleLightState.LowBeam | carla.VehicleLightState.HighBeam
    vehicle.set_light_state(carla.VehicleLightState(lights))
    
    return vehicle

def test1():
    vehicle = spawn_vehicle_with_lights_and_night_weather()
    print("Vehicle spawned with lights on, night weather set, and spectator position adjusted.")
    
    # Wait for 10 seconds before destroying the vehicle
    print("Waiting for 5 seconds before destroying the vehicle...")
    time.sleep(10)
    vehicle.destroy()
    print("Vehicle destroyed.")

def update_vehicle_lights(vehicle, speed_threshold=1.0):
    """
    Update vehicle light state based on speed
    :param vehicle: carla.Vehicle object
    :param speed_threshold: Speed threshold to consider the vehicle in motion (unit: m/s)
    """
    # Get vehicle speed (unit: m/s)
    velocity = vehicle.get_velocity()
    speed = math.sqrt(velocity.x**2 + velocity.y**2 + velocity.z**2)
    
    if speed > speed_threshold:
        # Driving state: turn on high beam and position lights
        lights = carla.VehicleLightState.Position | carla.VehicleLightState.HighBeam
        print(f"Vehicle in motion, speed: {speed:.2f} m/s, turning on high beam and position lights")
    else:
        # Parking state: turn on low beam, position lights, and brake lights
        lights = (carla.VehicleLightState.Position | 
                  carla.VehicleLightState.LowBeam | 
                  carla.VehicleLightState.Brake)
        print(f"Vehicle parked, speed: {speed:.2f} m/s, turning on low beam, position lights, and brake lights")
    
    vehicle.set_light_state(carla.VehicleLightState(lights))

def test2():
    # Connect to CARLA server
    client = carla.Client("localhost", 2000)
    client.set_timeout(10.0)
    world = client.get_world()

    # Set night weather
    night_weather = carla.WeatherParameters(
        cloudiness=80.0,
        precipitation=0.0,
        sun_altitude_angle=-90.0,
        fog_density=0.0,
        fog_distance=0.0,
        wetness=0.0
    )
    world.set_weather(night_weather)
    
    # Move spectator to a specified location
    spectator = world.get_spectator()
    spectator_transform = carla.Transform(
        carla.Location(x=-69.897507, y=25.723007, z=4.849240),
        carla.Rotation(pitch=-40.583885, yaw=-0.395325, roll=0.000021)
    )
    spectator.set_transform(spectator_transform)
    
    # Wait for 10 seconds before spawning the vehicle
    print("Waiting for 10 seconds before spawning the vehicle...")
    time.sleep(10)
    
    # Get blueprint library and choose a vehicle blueprint (Tesla Model3 in this case)
    blueprint_library = world.get_blueprint_library()
    vehicle_bp = blueprint_library.find('vehicle.tesla.model3')
    
    # Choose a spawn point
    spawn_points = world.get_map().get_spawn_points()
    spawn_point = spawn_points[0] if spawn_points else carla.Transform()

    # Spawn the vehicle
    vehicle = world.spawn_actor(vehicle_bp, spawn_point)
    print("Vehicle spawned.")
    
    # Automatically enable vehicle autopilot mode
    vehicle.set_autopilot(True)
    print("Autopilot mode enabled.")
    
    try:
        # Continuously update light state during simulation (update every 0.1 seconds)
        while True:
            update_vehicle_lights(vehicle)
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Exit command detected, preparing to destroy vehicle.")
    finally:
        # Wait for 10 seconds before destroying the vehicle
        print("Waiting for 10 seconds before destroying the vehicle...")
        time.sleep(10)
        vehicle.destroy()
        print("Vehicle destroyed.")

def test3():
    # Connect to CARLA server
    client = carla.Client("localhost", 2000)
    client.set_timeout(10.0)
    world = client.get_world() 

    weather_setting = {'sun_altitude_angle':90.0}
    my_weather = WeatherManager(weather_setting)

    night_weather = carla.WeatherParameters(
        cloudiness=80.0,
        precipitation=0.0,
        sun_altitude_angle=my_weather.sun_altitude_angle,
        fog_density=0.0,
        fog_distance=0.0,
        wetness=0.0
    )
    world.set_weather(night_weather)
    
    # Move spectator to a specified location
    spectator = world.get_spectator()
    spectator_transform = carla.Transform(
        carla.Location(x=-69.897507, y=25.723007, z=4.849240),
        carla.Rotation(pitch=-40.583885, yaw=-0.395325, roll=0.000021)
    )
    spectator.set_transform(spectator_transform)
    
    # Wait for 10 seconds before spawning the vehicle
    print("Waiting for 10 seconds before spawning the vehicle...")
    time.sleep(3)
    
    # Get blueprint library and choose a vehicle blueprint (Tesla Model3 in this case)
    blueprint_library = world.get_blueprint_library()
    vehicle_bp = blueprint_library.find('vehicle.tesla.model3')
    
    # Choose a spawn point
    spawn_points = world.get_map().get_spawn_points()
    spawn_point = spawn_points[0] if spawn_points else carla.Transform()

    # Spawn the vehicle
    vehicle = world.spawn_actor(vehicle_bp, spawn_point)

    VehicleManager.update_vehicle_lights(vehicle, my_weather)

    print("Vehicle spawned with lights on, night weather set, and spectator position adjusted.")
    
    # Wait for 10 seconds before destroying the vehicle
    print("Waiting for 5 seconds before destroying the vehicle...")
    time.sleep(10)
    vehicle.destroy()
    print("Vehicle destroyed.")

if __name__ == '__main__':
    # test1()
    # test2()

    test3()
    
