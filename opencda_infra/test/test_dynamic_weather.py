# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import time
import math

def interpolate_weather(time_factor):
    """Generate a weather condition that changes lighting based on time factor [0, 1]."""
    sun_altitude = 90 * math.sin(2 * math.pi * time_factor)  # ranges from 0 to 90 degrees
    sun_azimuth = 360 * time_factor  # full day cycle
    cloudiness = 50 + 50 * math.sin(2 * math.pi * time_factor)

    weather = carla.WeatherParameters(
        cloudiness=cloudiness,
        sun_altitude_angle=sun_altitude,
        sun_azimuth_angle=sun_azimuth,
        precipitation=0.0,
        fog_density=0.0,
        wetness=0.0
    )
    return weather

client = carla.Client('localhost', 2000)
client.set_timeout(10.0)
world = client.get_world()

duration = 60.0  # seconds
start_time = time.time()

while True:
    elapsed = time.time() - start_time
    time_factor = (elapsed % duration) / duration  # loops from 0 to 1
    dynamic_weather = interpolate_weather(time_factor)
    world.set_weather(dynamic_weather)
    time.sleep(0.2)

