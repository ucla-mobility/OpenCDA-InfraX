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
    client = carla.Client("localhost", 2000)
    client.set_timeout(10.0)

    # Load world
    world = client.get_world()

    # Get blueprint library
    blueprint_library = world.get_blueprint_library()

    # Find the desired vehicle blueprint
    # blueprint = blueprint_library.find("vehicle.harley-davidson.low_rider")
    # blueprint = blueprint_library.find("vehicle.diamondback.century")
    # blueprint = blueprint_library.find("vehicle.kawasaki.ninja")
    # blueprint = blueprint_library.find("vehicle.kawasaki.ninja")
    # blueprint = blueprint_library.find("vehicle.bh.crossbike") 
    blueprint = blueprint_library.find("vehicle.gazelle.omafiets")

    # Choose a spawn point
    spawn_point = world.get_map().get_spawn_points()[0]

    # Spawn the vehicle
    vehicle = world.try_spawn_actor(blueprint, spawn_point)
    if vehicle is None:
        print("Failed to spawn the vehicle.")
        return

    print(f"Spawned vehicle ID: {vehicle.id}")

    # Let the world tick so transform becomes valid
    time.sleep(1)

    # Get the vehicle transform and bounding box
    transform = vehicle.get_transform()
    bbox = vehicle.bounding_box

    # Local (relative to vehicle center)
    print("\nBounding Box (local frame):")
    print(f"  Location: {bbox.location}")
    # convert location to list
    location_list = [bbox.location.x, bbox.location.y, bbox.location.z]
    print(f"  Location: {location_list}")
    # convert extent to list
    extent_list = [bbox.extent.x, bbox.extent.y, bbox.extent.z]
    print(f"  Extent: {extent_list}")
    print(f"  Extent: {bbox.extent}")

    # World position of bounding box center
    bbox_world = transform.transform(bbox.location)
    print("\nBounding Box (world frame):")
    print(f"  World Location: {bbox_world}")

    # Optional: draw bounding box for visualization
    world.debug.draw_box(
        box=bbox,
        rotation=transform.rotation,
        thickness=0.1,
        color=carla.Color(255, 0, 0),
        life_time=10.0
    )

    # Clean up after a while
    time.sleep(10)
    vehicle.destroy()
    print("Vehicle destroyed.")

if __name__ == "__main__":
    main()
