# Traffic Generation

In the yaml file you can configure the traffic situation of the CARLA World by modifying the following content:

```yaml
bg_veh_base: &bg_veh_base
  spawn_position: [12.00, 192.31, 0.3, 0, -90, 0]
  destination: [67.12, 150.2, 1.0]
  class: 'car'
  model_index: 0
  color: 'defualt'
  autopilot: true
  auto_lane_change: false
  ignore_lights_percentage: 0 
  ignore_signs_percentage: 0 
  distance_to_leading_vehicle: 5 
  ignore_vehicles_percentage: 0
  speed_perc: -50  
  route: # if autopilot is false, then route is required
    - [12.00, 192.31, 0.3]
    - [67.12, 150.2, 1.0]

bg_ped_base: &bg_ped_base
  ai_control: false # no ai control means that the pedestrian can go on the traffic road; with ai control, the pedestrian can cross the curb
  number: 2
  spawn_position: [12.00, 192.31, 0.3, 0, -90, 0]
  spawn_position_s: [-58.248814, 2.452211, 0.675224, 0, 0, 0]
  spawn_position_e: [-60, 1, 0.675224, 0, 0, 0]
  destination: [67.12, 150.2, 1.0]  
  dest_dev: 1
  model_index: 0  # model index of the pedestrian
  speed: 1.4 # speed of the pedestrian or max speed under ai control
  speed_dev: 0.4

carla_traffic_manager:
  sync_mode: true
  global_distance: 5 
  global_speed_perc: -100
  set_osm_mode: true
  auto_lane_change: false
  ignore_lights_percentage: 0
  random: true
  vehicle_list: ~ 
  range:
    - [-43.215565, -41.123116, 116.125221, 116.262947, 3, 1, 10]
    - [-90.320038, -66.448021, 24.624617, 29.083090, 1, 1, 10]
    - [-20.715490, 77.552086, 12.932175, 16.548937, 3 ,1, 20]
    - [-50.665985, -48.773632, -44.805645, -2.390233, 1, 3, 20]
    - [-45.378975, -44.960098, 40.750000, 110.034157, 1, 3, 20]

traffic_manager:
  sync_mode: true
  set_osm_mode: true
  global_distance: 5 
  global_speed_perc: -100
  auto_lane_change: false
  ignore_lights_percentage: 0 
  random: true
  spawn_type: 'range'
  veh_list: ~
  range:
    - [-42.215565, -41.123116, 116.125221, 116.262947, 3, 1, 10]
    - [-88.320038, -66.448021, 24.624617, 29.083090, 1, 1, 10]
    - [-20.325490, 77.552086, 12.932175, 16.548937, 3 ,1, 20]
    - [-50.665985, -48.773632, -44.805645, -2.390233, 1, 3, 20]
    - [-45.378975, -44.960098, 40.750000, 110.034157, 1, 3, 20]
    
  ped_range:
    - <<: *bg_ped_base
      ai_control: true
      number_min: 2
      number_max: 7
      spawn_position_s: [-60, 1, 0.675224, 0, 0, 0]
      spawn_position_e: [-58.248814, 2.452211, 0.675224, 0, 0, 0]
      destination: [-36.775173, 3.253091, 1.030182, 0, 0, 0]
      dest_dev: 3
      model_index: 5
      speed: 1.5
      speed_dev: 0.4
    - <<: *bg_ped_base
      ai_control: true
      number_min: 2
      number_max: 2
      spawn_position_s: [-61.55124282836914, -4.504062175750732, 1.458730, 0, -180, 0]
      spawn_position_e: [-57.86287307739258, -2.7705883979797363, 1.458730, 0, -180, 0]
      destination: [-28.412431716918945, 4.3320136070251465, 1.334728, 0, -180, 0]
      dest_dev: 2
      model_index: 7
      speed: 1.2
      speed_dev: 0.6
```

**Background Vehicle Base Configuration**

- `spawn_position` : `[x, y, z, roll, yall, pitch]`. The position and the orientation of the spawning vehicle.
- `destination` : `[x, y, z, roll, yall, pitch]`. The final position and orientation of the vehicle during the simulation.
- `class` : string type, the class of the vehicle could be one of the following: `'car'`, `'truck'`, `'van'`, `'cyclist'`, or `'bus'`.
- `model_index` : int type, the index corresponding to the model of the vehicle.
- `color` : string type, the color of the vehicle could be one of the following: `'defualt'`, `'random'`, `'white'`, `'black'`, `'red'`, `'green'`, `'blue'`, `'yellow'`, or `'cyan'`.
- `autopilot` : bool type, enables or disables autopilot of the vehicle
- `auto_lane_change` : bool type, enables or disables the vehicles to perform lane change.
- `ignore_lights_percentage` : float type, whether set the traffic ignore traffic lights, 0 is not to ignore, 100 is to ignore.
- `ignore_signs_percentage` : float type, whether set the traffic ignore traffic signs, 0 is not to ignore, 100 is to ignore.
- `distance_to_leading_vehicle` : float type, distance in meters to the leading vehicle
- `ignore_vehicles_percentage` : float type, whether set the traffic ignore vehicles, 0 is not to ignore, 100 is to ignore
- `speed_perc` : float type, sets the difference the vehicle’s intended speed and its current speed limit. Speed limits can be exceeded by setting the number to a negative value. Default is 30 km/h. Exceeding a speed limit can be done using negative percentages. For example, -300 will assign a speed of 90, 50 will assign a speed of 15.
- `route` : list, this defines the route that the vehicle travels and this is only required if `autopilot` is `false`.


**Background Pedestrian Base Configuration**

- `ai_control` : bool type, enables or disables AI control of the pedestrians. No AI control means that the pedestrian can go on the traffic road; with AI control, the pedestrian can cross the curb.
- `number` : 
- `spawn_position` : `[x, y, z, roll, yall, pitch]`. The position and the orientation of the spawning pedestrian. This is used for spawning a single pedestrian.
- `spawn_position_s` : `[x, y, z, roll, yall, pitch]`. The first corner point for constructing a rectangular box in which the pedestrians will spawn in. The `x`, `y`, and `z` coordinates are required, but the roll, yall, and pitch can be set to zero. 
- `spawn_position_e` : `[x, y, z, roll, yall, pitch]`. The diagonal corner point or the second corner point for constructing the a rectangular box in which the pedestrians will spawn in. The `x`, `y`, and `z` coordinates are required, but the roll, yall, and pitch can be set to zero. 
- `destination` : `[x, y, z, roll, yall, pitch]`. The final position and orientation of the pedestrian during the simulation. This is used for spawning a single pedestrian.
- `dest_dev` : float type, the maximum distance in meters that the pedestrians can be away from the specified destination. Used when spawning a group of pedestrians.
- `model_index` : int type, the index corresponding to the model of the pedestrian (when spawning a single pedestrian). When spawning a group of pedestrians, the model index value of the pedestrians will be randomly selected from the +3 and -3 index values from the given `model_index` value.
- `speed` : float type, the speed of the pedestrian or max speed when under AI control.
- `speed_dev` : float type, the maximum speed difference from the specified `speed` value that the pedestrians can travel in. Used when spawning a group of pedestrians.


**CARLA Traffic Manager Configuration:**

- `sync_mode` : bool type, it should be consistent with server’s sync setting.
- `set_osm_mode` : bool type, toggles the OSM mode.
- `global_distance` : float type, the minimum distance in meters that vehicles have to keep with the rest.
- `global_speed_perc` : float type, sets the difference the vehicle’s intended speed and its current speed limit. Speed limits can be exceeded by setting the number to a negative value. Default is 30 km/h. Exceeding a speed limit can be done using negative percentages. For example, -300 will assign a speed of 90, 50 will assign a speed of 15.
- `auto_lane_change` : bool type, enables or disables the vehicles to perform lane change.
- `ignore_lights_percentage` : float type, whether set the traffic ignore traffic lights, 0 is not to ignore, 100 is to ignore.
- `random` : bool type, whether to random select vehicles' color and model.

**Traffic Manager Configuration:**

- `sync_mode` : bool type, it should be consistent with server’s sync setting and the `sync_mode` under `carla_traffic_manager`.

- `set_osm_mode` : bool type, toggles the OSM mode. Should be consistent with the `set_osm_mode` value under `carla_traffic_manager`.

- `global_distance` : float type, the minimum distance in meters that vehicles have to keep with the rest. Should be consistent with the `global_distance` value under `carla_traffic_manager`.

- `global_speed_perc` : float type, sets the difference the vehicle’s intended speed and its current speed limit. Speed limits can be exceeded by setting the number to a negative value. Default is 30 km/h. Exceeding a speed limit can be done using negative percentages. For example, -300 will assign a speed of 90, 50 will assign a speed of 15. Should be consistent with the `global_speed_perc` value under `carla_traffic_manager`.

- `auto_lane_change` : bool type, enables or disables the vehicles to perform lane change. Should be consistent with the `auto_lane_change` value under `carla_traffic_manager`.

- `ignore_lights_percentage` : float type, whether set the traffic ignore traffic lights, 0 is not to ignore, 100 is to ignore. Should be consistent with the `ignore_lights_percentage` value under `carla_traffic_manager`.

- `random` : bool type, whether to random select vehicles' color and model. Should be consistent with the `random` value under `carla_traffic_manager`.

- `spawn_type` : string type, 'range', 'list', or 'mixed'.
    - `'range'` : vehicles will spawn in a given range, which will be specified under `range` and the parameter of `veh_list` will be set to `~`.
    - `'list'` : vehicles will be spawned individually under `veh_list`.
    - `'mixed'` : vehicles will be spawned individually and in a given range.

- `veh_list` : `~` or a list, each list item will be a `bg_ped_base` which defines the properties of the vehicle.

- `range` : list, set and defined if `veh_list` is `~`. The `range` is a single or multiple rectangular shaped boxes in which the vehicles will spawn in. The spawn range of the vehicles will be defined in the following format: `[x_min, x_max, y_min, y_max, x_step, y_step, veh_num]`.
    - `x_min` : float type, the minimum x-coordinate value of the range.
    - `x_max` : float type, the maximum x-coordinate value of the range.
    - `y_min` : float type, the minimum y-coordinate value of the range.
    - `y_max` : float type, the maximum y-coordinate value of the range.
    - `x_step` : float type, the x-distance between the vehicles that spawn within the range.Be careful to distinguish between x and y directions here. 
    - `y_step` : float type, the y-distance between the vehicles that spawn within the range.Be careful to distinguish between x and y directions here. 
    - `veh_num` : int type, the number of vehicles to spawn within the range.

  In a typical four-way crossing, you can define four rectangular regions (one for each direction) around the intersection.  
  Here's an example of town 10: ![Town10](figs/traffic_generation_town10.jpg)
  1. For each red rectangle, run `get_spectator_pos.py` in your own directory to obtain the two diagonal corner coordinates (as illustrated by the blue arrow).  
  2. Input these coordinates in the format: `x_min, x_max, y_min, y_max, x_step, y_step, vehicle_num`.

  *Note:*

  *Sometimes you may observe cars crowding the intersection and suspect the traffic lights aren’t functioning.* 
  *This might happen because vehicles were generated *past* the stop line, causing them to continue through the red light.*  
  *To fix this, shrink the red rectangles slightly and move them farther from the intersection, ensuring vehicles spawn **behind** the stop line.*

- `ped_range` : list, each list item will be a `bg_ped_base` which defines the properties of the group of pedestrians that will be spawned in a specified range.