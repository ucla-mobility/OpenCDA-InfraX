# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla

client = carla.Client('localhost', 2000)
client.set_timeout(5.0)

world = client.get_world()
blueprint_library = world.get_blueprint_library()

# fille all vehicle
vehicle_blueprints = blueprint_library.filter('vehicle.*')

# output all vehicle type_id
for bp in vehicle_blueprints:
    print(bp.id)

## ===== carla 0.9.12 type =====
# vehicle.audi.a2
# vehicle.mercedes.sprinter
# vehicle.chevrolet.impala
# vehicle.citroen.c3
# vehicle.tesla.model3
# vehicle.dodge.charger_police_2020
# vehicle.micro.microlino
# vehicle.dodge.charger_police
# vehicle.mercedes.coupe_2020
# vehicle.harley-davidson.low_rider
# vehicle.dodge.charger_2020
# vehicle.ford.ambulance
# vehicle.lincoln.mkz_2020
# vehicle.mini.cooper_s_2021
# vehicle.toyota.prius
# vehicle.ford.mustang
# vehicle.volkswagen.t2
# vehicle.carlamotors.firetruck
# vehicle.carlamotors.carlacola
# vehicle.vespa.zx125
# vehicle.nissan.patrol_2021
# vehicle.lincoln.mkz_2017
# vehicle.tesla.cybertruck
# vehicle.audi.etron
# vehicle.seat.leon
# vehicle.diamondback.century
# vehicle.gazelle.omafiets
# vehicle.bmw.grandtourer
# vehicle.bh.crossbike
# vehicle.kawasaki.ninja
# vehicle.yamaha.yzf
# vehicle.audi.tt
# vehicle.jeep.wrangler_rubicon
# vehicle.nissan.patrol
# vehicle.nissan.micra
# vehicle.mini.cooper_s
# vehicle.mercedes.coupe