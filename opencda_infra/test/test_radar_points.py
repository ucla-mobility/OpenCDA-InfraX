# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import open3d as o3d
import os
import numpy as np
import time

# Global list to store radar detection data (point cloud data)
radar_points = []

def radar_callback(data):
    """
    Callback function for radar sensor, converts polar coordinate data of each detection point
    to Cartesian coordinate data and adds it to the global list radar_points.
    """
    global radar_points
    for detection in data:
        # CARLA radar detection data includes:
        # detection.depth: target distance (meters)
        # detection.azimuth: horizontal angle (radians)
        # detection.altitude: vertical angle (radians)
        # detection.velocity: relative velocity (not used here)
        # Convert polar coordinates to Cartesian coordinates:
        # x = depth * cos(altitude) * cos(azimuth)
        # y = depth * cos(altitude) * sin(azimuth)
        # z = depth * sin(altitude)
        x = detection.depth * np.cos(detection.altitude) * np.cos(detection.azimuth)
        y = detection.depth * np.cos(detection.altitude) * np.sin(detection.azimuth)
        z = detection.depth * np.sin(detection.altitude)
        radar_points.append([x, y, z])

def main():
    global radar_points

    # Connect to the CARLA server
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    blueprint_library = world.get_blueprint_library()

    # Spawn a vehicle (as the mounting object for the sensor)
    vehicle_bp = blueprint_library.filter('vehicle.*')[0]
    spawn_points = world.get_map().get_spawn_points()
    if len(spawn_points) == 0:
        print("No available spawn points!")
        return
    vehicle = world.spawn_actor(vehicle_bp, spawn_points[0])
    print("Vehicle spawned")

    # Set up the radar sensor blueprint
    radar_bp = blueprint_library.find('sensor.other.radar')
    # Set radar parameters as needed (e.g., simulate 64-line 50m or 100m, 128-line 100m)
    # Adjust according to product specifications:
    # For 64-line 50m version: set range=50
    # For 64-line 100m version: set range=100
    # For 128-line 100m version: may need to choose a different blueprint or adjust the number of lines (example sets range=100)
    radar_bp.set_attribute('horizontal_fov', '30')  # Horizontal field of view (degrees)
    radar_bp.set_attribute('vertical_fov', '20')    # Vertical field of view (degrees)
    radar_bp.set_attribute('range', '100')  
    radar_bp.set_attribute('points_per_second','15000')        # Range (meters), can be changed to 50 or 100 as needed

    # Attach the radar sensor to the vehicle, set the appropriate mounting position (e.g., 2.5m above the vehicle)
    radar_transform = carla.Transform(carla.Location(x=0.0, z=2.5))
    radar_sensor = world.spawn_actor(radar_bp, radar_transform, attach_to=vehicle)
    print("Radar sensor spawned and attached")

    # Start listening to radar data
    radar_sensor.listen(radar_callback)
    print("Start collecting radar data for 10 seconds...")
    time.sleep(0.1)  # Collect data for 10 seconds

    # Stop the radar sensor
    radar_sensor.stop()
    print("Data collection finished")

    # Check if any data was collected
    if len(radar_points) == 0:
        print("No radar data collected!")
        return

    # Convert the collected data to a numpy array
    points_np = np.array(radar_points, dtype=np.float64)

    # Create a point cloud object using Open3D
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(points_np)

    # Optional: visualize the point cloud
    o3d.visualization.draw_geometries([pcd])

    # Save the point cloud as a PCD file
    output_filename = "./data_dumping/test/radar_points.pcd"
    # Make sure the directory exists
    os.makedirs(os.path.dirname(output_filename), exist_ok=True)

    o3d.io.write_point_cloud(output_filename, pcd)
    print(f"Point cloud data saved as {output_filename}")

    # Clean up the created CARLA actors
    radar_sensor.destroy()
    vehicle.destroy()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Program interrupted, cleaning up resources...")


