# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import time

def main():
    # Connect to CARLA server
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()

    # Get blueprint for a vehicle
    blueprint_library = world.get_blueprint_library()
    vehicle_bp = blueprint_library.filter('vehicle.tesla.model3')[0]

    # Spawn point
    spawn_points = world.get_map().get_spawn_points()
    spawn_point = spawn_points[0]

    # Spawn the vehicle
    vehicle = world.spawn_actor(vehicle_bp, spawn_point)
    print("Spawned vehicle!")

    # Enable autopilot (Traffic Manager port: 8000)
    vehicle.set_autopilot(True, 8000)

    # Tick-based loop
    for i in range(100):
        control = vehicle.get_control()
        print(control)
        print(f"[{i:03d}] Throttle: {control.throttle:.2f}, Steer: {control.steer:.2f}, Brake: {control.brake:.2f}")
        time.sleep(0.1)  # Wait between frames

    # Clean up
    print("Destroying vehicle...")
    vehicle.destroy()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("Script interrupted by user.")
