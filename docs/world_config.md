# World Configuration

In the yaml file, you can configure the scenario CARLA World by modifying the following content: 

```yaml
file_save: true # The main variable to control if files can be saved
output_directory: ~ # Example: '/media/guest/LidarData/data_dumping2'
world: # Parameters tested in the world configuration
  sync_mode: true
  town: 'Town10HD_Opt' # The CARLA town map being used
  client_port: 2000 # Port for the CARLA client
  fixed_delta_seconds: &delta 0.1 # Frame rate: 1/delta = 10 Hz (0.1), 20 Hz (0.05) 
  seed: 10 # Seed for deterministic behavior
  spectator_pos: [-46.734985, 21.328648, 71.006561, -90.00, 0.00, 0.00] 
  # Position of the spectator camera (x, y, z, roll, pitch, yaw)
  time_period: 180 # Simulation time duration in seconds 

  weather:
    sun_altitude_angle: 90 # Sun position: 90 is midday, -90 is midnight 
    cloudiness: 0 # Cloud coverage: 0 is clear, 100 is fully cloudy 
    precipitation: 0 # Rain intensity: 0 is no rain, 100 is heaviest rain 
    precipitation_deposits: 0 # Puddle formation: 0 is dry, 100 is completely covered in water 
    wind_intensity: 0 # Wind effect on the rain
    fog_density: 0 # Fog thickness: 100 is the densest 
    fog_distance: 0  # Distance where fog starts, ranging from 0 to infinity
    fog_falloff: 0 # Fog density falloff: higher values mean denser fog at lower altitudes
    wetness: 0 # Road wetness level
```

**File Management:**

- `file_save`: Enables or disables file saving.
- `output_directory`: Specifies where output files are stored.

**World Configuration:**

- `sync_mode`: Enables synchronous mode for simulation consistency.
- `town`: Defines which CARLA town (map) is used. You can check out the detailed layout on the [CARLA official map documentation](https://carla.readthedocs.io/en/latest/core_map/#non-layered-maps).
- `client_port`: Specifies the port number for connecting to the CARLA client, with default port 2000.
- `fixed_delta_seconds`: Controls the simulation timestep. The frame rate is calculated as [1 / fixed_delta_seconds], e.g., `0.1` → 10 Hz, `0.05` → 20 Hz.
- `seed`: Ensures deterministic behavior for reproducibility.
- `spectator_pos`: Sets the spectator (camera) viewpoint in the simulation. It is typically positioned directly above the intersection, looking straight downward(like our examples in Quick Start). Therefore, the pitch is set to -90, with yaw and roll both set to 0 in the format `(x, y, z, pitch, yaw, roll)`.
- `time_period`: Determines the duration of the scenario, measured in total number of frames.

**Weather Configuration:**

- ☀️`sun_altitude_angle`*(float - degrees)*: Adjusts the sun’s position for time-of-day effects. Values range from -90 to 90 corresponding to midnight and midday each.

- ☁️`cloudiness`*(float)*: Controls the cloud coverage, with values range from 0 to 100. `0` means clear sky, `100` means fully overcast.
![Cloudiness 0](../figs/cloud_0.jpg)
*Cloudiness set to 0 — Super clear and perfect visibility.*
![Cloudiness 50](../figs/cloud_50.jpg)
*Cloudiness set to 50 — Pretty cloudy but decent visibility.*
![Cloudiness 100](../figs/cloud_100.jpg)
*Cloudiness set to 100 — fully overcast sky like midnight.*

- 🌧️ `precipitation`*(float)*: Defines the intensity of rain, with values range from 0 to 100, being 0 none at all and 100 a heavy rain. 
![Rain 50](../figs/rain_50.jpg)  
*Precipitation = 50 — Moderate rain, not really noticeable.*
![Rain 100](../figs/rain_100.jpg)  
*Precipitation = 100 — Heavy rain, more noticeable but does not affect the display much.*


- 💧`precipitation_deposits`*(float)*: Determines puddle formation on roads, with values range from 0 to 100, being 0 none at all and 100 a road completely capped with water. Puddles will always appear at the same location, as they are created with static noise.
![Puddle 50 - 1](../figs/precipitation_deposits_50_1.jpg)  
*Precipitation Deposits = 50 — Medium to high road wetness with shallow puddles.*
![Puddle 50 - 2](../figs/precipitation_deposits_50_2.jpg)  
*Precipitation Deposits = 50 — Medium to high road wetness with shallow puddles.*
![Puddle 100 - 1](../figs/precipitation_deposits_100_1.jpg)  
*Precipitation Deposits = 100 — Fully flooded road surface, highly reflective.*
![Puddle 100 - 2](../figs/precipitation_deposits_100_2.jpg)  
*Precipitation Deposits = 100 — Fully flooded road surface, highly reflective.*

- 🌬️`wind_intensity`*(float)*: Influences how rain and tree leaves are affected by wind, with values from 0, no wind at all, to 100, a strong wind.

- 🌫️`fog_density`*(float)*: Sets the density of fog in the environment, with values range from 0 to 100. Note that it only affects the RGB camera sensors.
![Fog 50 - 1](../figs/fog_50_1.jpg)  
*Fog Density = 50 — Really foggy, obscuring almost everything on the background.*
![Fog 50 - 2](../figs/fog_50_2.jpg)  
*Fog Density = 50 — Really foggy, obscuring almost everything on the background.*

- 🌫️`fog_distance`*(float)*: Specifies how far fog starts from the observer, with values range from 0 to infinite.
![Fog Distance 20 - 1](../figs/fog_20_distance_20_1.jpg)  
*Fog Density = 20 & Fog Distance = 20 — Medium Fog.*
![Fog Distance 20 - 2](../figs/fog_20_distance_20_2.jpg)  
*Fog Density = 20 & Fog Distance = 20 — Medium Fog.*

- 🌫️`fog_falloff`*(float)*: Adjusts the density falloff of fog with values from 0 to infinity. The bigger the value, the more dense and heavy it will be, and the fog will reach smaller heights. For more detailed documentations, please refer to  [Fog Height Falloff in the UE docs](https://docs.unrealengine.com/en-US/Engine/Actors/FogEffects/HeightFog/index.html#:~:text=Using%20Exponential%20Height%20Fog%20Features,-The%20sections%20below&text=Add%20a%20second%20fog%20layer,height%20falloff%2C%20and%20height%20offset).
![Fog Falloff 5 - 2](../figs/fog_20_distance_20_falloff_5_2.jpg) 
*Fog Falloff = 5* 
![Fog Falloff 5 - 3](../figs/fog_20_distance_20_falloff_5_3.jpg)  
*Fog Falloff = 5 — Fog is concentrated closer to the ground, lower vertical visibility.*
![Fog Falloff 20 - 1](../figs/fog_20_distance_20_falloff_20_1.jpg)  
*Fog Falloff = 20*
![Fog Falloff 20 - 2](../figs/fog_20_distance_20_falloff_20_2.jpg)  
*Fog Falloff = 20 — Dense and heavy fog, sharply confined near the road.*

- 🚗`wetness`*(float)*: Simulates wet road conditions. 
![Wetness 100](../figs/wet_100_1.jpg)  
*Wetness = 100 — Similar to `rain_deposit = 30`*