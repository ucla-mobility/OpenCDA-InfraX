# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import time
import csv
import os
import math


# Define radar data callback function
def radar_callback(data):
    if radar_mode == "3d":
        # Save all detections in the current frame to a CSV file
        detection_id = 0
        for detection in data:
            csv_writer.writerow([data.frame, data.timestamp, detection_id, 
                                 detection.depth, detection.azimuth, detection.altitude, detection.velocity])
            detection_id += 1
        csv_file.flush()  # Flush to disk
    elif radar_mode == "4d":
        # Convert polar coordinates to Cartesian coordinates and attach radial velocity,
        # then save as a PCD point cloud file
        points = []
        for detection in data:
            depth = detection.depth
            azimuth = detection.azimuth
            altitude = detection.altitude
            # Convert from polar to Cartesian coordinates (assuming sensor coordinate system)
            x = depth * math.cos(altitude) * math.cos(azimuth)
            y = depth * math.cos(altitude) * math.sin(azimuth)
            z = depth * math.sin(altitude)
            v = detection.velocity
            points.append((x, y, z, v))
        # Generate the PCD file for the current frame
        filename = os.path.join(output_dir, f"frame_{data.frame}.pcd")
        write_pcd(filename, points)

def write_pcd(filename, points):
    """
    Generate a simple ASCII PCD file containing fields x, y, z, velocity.
    """
    header = []
    header.append("# .PCD v0.7 - Point Cloud Data file format")
    header.append("VERSION 0.7")
    header.append("FIELDS x y z velocity")
    header.append("SIZE 4 4 4 4")
    header.append("TYPE F F F F")
    header.append("COUNT 1 1 1 1")
    header.append(f"WIDTH {len(points)}")
    header.append("HEIGHT 1")
    header.append("VIEWPOINT 0 0 0 1 0 0 0")
    header.append(f"POINTS {len(points)}")
    header.append("DATA ascii")
    
    with open(filename, 'w') as f:
        for line in header:
            f.write(line + "\n")
        for pt in points:
            f.write(f"{pt[0]} {pt[1]} {pt[2]} {pt[3]}\n")

if __name__ == "__main__":

    # -------------------------------
    # Select save mode: "3d" or "4d"
    # "3d": Save as CSV (common 3D radar format)
    # "4d": Save as point cloud (PCD file)
    radar_mode = "3d"  # Change to "4d" to switch mode
    # -------------------------------

    # Connect to the CARLA server
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()
    # settings = world.get_settings()
    # settings.synchronous_mode = True
    # settings.fixed_delta_seconds = 0.1
    # world.apply_settings(settings)
    blueprint_library = world.get_blueprint_library()

    # Spawn a test vehicle
    vehicle_bp = blueprint_library.filter('vehicle.tesla.model3')[0]
    spawn_point = world.get_map().get_spawn_points()[0]
    vehicle = world.spawn_actor(vehicle_bp, spawn_point)

    # Create a radar sensor and set its parameters
    radar_bp = blueprint_library.find('sensor.other.radar')
    radar_bp.set_attribute('horizontal_fov', '35')  # Horizontal field of view
    radar_bp.set_attribute('vertical_fov', '20')    # Vertical field of view
    radar_bp.set_attribute('range', '100')          # Detection range
    radar_bp.set_attribute('points_per_second', '250000')  # Points per second
    # station location
    pos_x = -22.936777
    pos_y = 125.688789
    pos_z = 2.086576
    pitch = -12.519777
    yaw = 23.104479
    roll = 0.000038
    radar_transform = carla.Transform(carla.Location(x=2.0, z=1.0))  # Mounting location
    radar_sensor = world.spawn_actor(radar_bp, radar_transform, attach_to=vehicle)

    # radar_transform = carla.Transform(carla.Location(x=pos_x, y=pos_y, z=pos_z), 
    #                                   carla.Rotation(pitch=pitch, yaw=yaw, roll=roll))
    # radar_sensor = world.spawn_actor(radar_bp, radar_transform, attach_to=None)

    # Create storage directory or file based on the selected mode
    if radar_mode == "3d":
        csv_filename = "./data_dumping/radar_3d.csv"
        csv_file = open(csv_filename, mode='w', newline='')
        csv_writer = csv.writer(csv_file)
        # Write CSV header information
        csv_writer.writerow(["frame", "timestamp", "detection_id", "depth", "azimuth", "altitude", "radial_velocity"])
    elif radar_mode == "4d":
        output_dir = "./data_dumping/radar_4d_frames"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    # Bind the radar data callback
    radar_sensor.listen(lambda data: radar_callback(data))
    # print vehicle velocity
    print("vehicle velocity:", vehicle.get_velocity())

    try:
        print(f"Starting to collect {radar_mode} radar data for 2 seconds...")
        time.sleep(2)  # Collect data for 10 seconds
    finally:
        radar_sensor.destroy()
        vehicle.destroy()
        if radar_mode == "3d":
            csv_file.close()

    print("Data collection completed and saved.")

