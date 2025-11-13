# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import math 

def get_vehicles_in_range(world, center_location, radius):
    vehicles_in_range = []

    for actor in world.get_actors().filter('vehicle.*'):
        vehicle_location = actor.get_location()
        distance = math.sqrt((vehicle_location.x - center_location.x)**2 + (vehicle_location.y - center_location.y)**2)

        if distance <= radius:
            vehicles_in_range.append(vehicle_location)

    return vehicles_in_range

if __name__ == "__main__":
    pass
