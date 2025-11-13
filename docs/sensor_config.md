# Sensor Configuration

```yaml
rsu_list:
  - <<: *rsu_base
    id: 126
    center_pos: [-46.734985, 21.328648, 0.00]
    sensors:
      <<: *sensors_base
      cameras:
        <<: *camera_base
        visualize: [] 
        num: 8 
        positions:
          - [-64.29209899902344, 12.52602481842041, 5.547888278961182, -22.624597549438477, 171.03494262695312, 3.248898428864777e-05]
          - [-63.6324462890625, 12.56075668334961, 5.278133392333984, -20.787221908569336, 8.308538436889648, 8.435867493972182e-05]

          - [-32.24207305908203, 28.11884307861328, 5.372889518737793, -27.683929443359375, -162.25100708007812, 9.207586117554456e-05]
          - [-31.57906723022461, 27.980175018310547, 5.426804065704346, -28.6546630859375, 6.979598522186279, 0.00010957654740195721]

          - [-41.07182693481445, 20.097274780273438, 5.4170823097229, -30.547117233276367, -98.41942596435547, 0.00014077361265663058]
          - [-41.18569564819336, 20.93471336364746, 5.289708614349365, -30.270536422729492, 107.18321228027344, 8.007326687220484e-05]

          - [-53.080169677734375, 19.649686813354492, 5.529454708099365, -30.589786529541016, -81.1341781616211, 0.0001011635540635325]
          - [-53.061946868896484, 20.27582550048828, 5.428524494171143, -26.516328811645508, 89.80277252197266, 0.00010495568858459592]
        parameters:
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
          - image_size_x: 1920
            image_size_y: 1080
            fov: 90
        frame_rate: 10 
        save: [1,1,1,1,1,1,1,1]
      lidars:
        <<: *lidar_base
        visualize: [] 
        frame_rate: 10 
        num: 2 
        positions:
          - [-61.889827728271484, 20.25143814086914, 2.7745018005371094,0, 0, 0]
          - [-32.52262878417969, 20.264415740966797, 3.9358439445495605, 0, 0, 0]
        parameters:
          - channels: 64 # default: 32
            range: 100.0 # default: 10.0 
            points_per_second: 1000000 # default: 56000
            rotation_frequency: 10.0 # default: 10.0
          - channels: 64 # default: 32
            range: 100.0 # default: 10.0 
            points_per_second: 1000000 # default: 56000
            rotation_frequency: 10.0 # default: 10.0
        save: [1,1]
      radars: 
        <<: *radar_base 
        positions:
          - [-26.902000, 185.582062, 8.447931, 0.0, 0.00, 0.00]
        parameters:
          - range: 20.0
            horizontal_fov: 35
            vertical_fov: 20
```

**RSU List Configuration**

- `id` : int type, id number of the road side unit (RSU).
- `center_pos` : `[x, y, z]`, center position of the RSU, the `z` coordinate is set to 0 typically.
- `sensors` : define the sensors of the RSU.
    - `cameras` : define camera parameters.
        - `visualize`: takes a list of the index of camera images needed to be visualized. list `[0,1,2]` means index of camera images need to be visualized. `0` or empty list means no visualization for camera.
        - `num` : int type, specifying the number of cameras. **Note that the number of sensors here must be consistent with the following number of positions.**
        - `positions` : takes a list of the position and orientation of each camera. The position and orientation of each camera should be provided in the following format: `[x, y, z, roll, yall, pitch]`. 
        
        To obtain these values:

        Run the provided script (`get_spectator_pos.py`) from your local directory:
          
          `python /home/OpenCDA-Infra/opencda_infra/utils/get_spectator_pos.py`

        Example output:

            transform: Transform(Location(x=-41.195156, y=-106.972687, z=0.868960), 
                                  Rotation(pitch=-88.999847, yaw=135.324844, roll=-0.000685))

            transform_list: [-41.19515609741211, -106.97268676757812, 0.8689604997634888]

            total_list: [-41.19515609741211, -106.97268676757812, 0.8689604997634888, 
                          -88.99984741210938, 135.32484436035156, -0.0006847734330222011]

        Then input the `total_list` values into the `positions` field.

        - `parameters` : define the parameters of each camera.
            - `image_size_x` : float type, width of camera frame in pixels.
            - `image_size_y` : float type, height of camera frame in pixels.
            - `fov` : float type, field of view in degrees.
        - `frame_rate` : int type, frame rate of the cameras.
        - `save` : select the camera and toggle their data saving option. For example, `save : [1, 1, 0]`. This means that there are 3 cameras. The first and the second camera will have their data saved since their save option is toggled on, but the third camera data will not be saved since the camera save option is toggled off. 
    - `lidar` : define lidar parameters.
        - `visualize`: takes a list of the index of lidar images needed to be visualized. Empty list means no visualization for lidar.
        - `frame_rate` : int type, frame rate of the lidars.
        - `num` : int type, specifying the number of lidars.
        - `positions` : takes a list of the position and orientation of each lidar. The position and orientation of each lidar should be provided in the following format: `[x, y, z, roll, yall, pitch]`.
        - `parameters` : define the parameters of each lidar.
            - `channels` : int type, number of vertical laser beams the lidar sensor uses to scan the environment.
            - `range` : float type, the maximum distance in meters that the lidar can detect objects.
            - `points_per_second` : int type, the number of data points the lidar can generate per second.
            - `rotation_frequency` : float type, the number of full rotations the lidar can make per second. 
    - `radar` : define radar parameters.
        - `positions` : takes a list of the position and orientation of each radar. The position and orientation of each radar should be provided in the following format: `[x, y, z, roll, yall, pitch]`.
        - `parameters` : define the parameters of each radar.
            - `range` : float type, the maximum distance in meters that the radar can detect objects.
            - `horizontal_fov` : float type, horizontal field of view of the radar in degrees.
            - `vertical_fov` : float type, vertical field of view of the radar in degrees.