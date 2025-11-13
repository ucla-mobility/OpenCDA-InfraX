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

def main():
    # Connect to the CARLA server
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)

    # Get the world
    world = client.get_world()

    # Set cloudy weather
    weather = carla.WeatherParameters(
        cloudiness=50.0,  # 0 = clear, 100 = fully cloudy
        precipitation=0.0,  # No rain
        precipitation_deposits=0.0,  # No puddles
        wind_intensity=10.0,  # Some wind
        sun_azimuth_angle=0.0,  # Optional: sun position
        sun_altitude_angle=90.0  # Optional: sun altitude
    )

    world.set_weather(weather)
    print("Weather set to cloudy!")

if __name__ == '__main__':
    main()

