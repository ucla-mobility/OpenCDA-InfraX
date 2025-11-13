# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import re

def parse_transform(coord_str):
    """
    Parse the coordinate string, format example:
    "Location(x=-57.006264, y=41.142826, z=7.048661), Rotation(pitch=-29.862303, yaw=-50.417439, roll=-0.000305)"
    Return a carla.Transform object.
    """
    pattern = (r'Location\(x=([-\d.]+), y=([-\d.]+), z=([-\d.]+)\),\s*'
               r'Rotation\(pitch=([-\d.]+), yaw=([-\d.]+), roll=([-\d.]+)\)')
    match = re.match(pattern, coord_str.strip())
    if match:
        x, y, z, pitch, yaw, roll = map(float, match.groups())
    
    return x, y, z, pitch, yaw, roll

def main2():
    coord_str = "Location(x=-17.765059, y=57.844505, z=7.742600), Rotation(pitch=-36.539787, yaw=-123.163246, roll=-0.002413)"
    x, y, z, pitch, yaw, roll = parse_transform(coord_str)  

    x,y,z= 9.988923072814941, 13.21242904663086, 0.6926480531692505 # -46.793716, 0.381073, 71.006561
    pitch = -3.051758176297881e-05
    yaw = -179.83584594726562
    roll = 0.05856204032897949

    # x,y,z = -41.26327896118164, 20.26800537109375, 5.5668511390686035
    # pitch, yaw, roll = -27.26205062866211, 7.410919666290283, 2.3171116481535137e-05

    # Connect to the CARLA simulator.
    # This script assumes that the CARLA server is running on localhost at port 2000.
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)
    world = client.get_world()

    # Retrieve the spectator, which represents the current view in CARLA.
    spectator = world.get_spectator()

    # Create a new transform for the spectator.
    # Note:
    # - The location is defined by (x, y, z).
    # - The rotation is defined by CARLA as (pitch, yaw, roll). However, the user inputs
    #   the rotation as (pitch, roll, yaw). So we must remap:
    #       pitch -> pitch
    #       yaw   -> the 6th argument (yaw)
    #       roll  -> the 5th argument (roll)
    transform = carla.Transform(
        carla.Location(x, y, z),
        carla.Rotation(pitch, yaw, roll)
    )

    # Set the spectator's transform, which positions and orients the view.
    spectator.set_transform(transform)

    # Output a confirmation message.
    print("Spectator pose set successfully:")
    print(f"Location: x = {x}, y = {y}, z = {z}")
    print(f"Rotation: pitch = {pitch}, yaw = {yaw}, roll = {roll}")

if __name__ == "__main__":
    # main()
    main2()
