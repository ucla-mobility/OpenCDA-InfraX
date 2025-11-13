# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

class WeatherManager(object):
    def __init__(self, weather_settings):
        self.sun_altitude_angle = weather_settings['sun_altitude_angle']
        self.cloudiness = weather_settings['cloudiness']
        self.wind_intensity=weather_settings['wind_intensity']
        self.precipitation=weather_settings['precipitation']
        self.precipitation_deposits=weather_settings['precipitation_deposits']
        self.fog_density=weather_settings['fog_density']
        self.fog_distance=weather_settings['fog_distance']
        self.fog_falloff=weather_settings['fog_falloff']
        self.wetness=weather_settings['wetness']

