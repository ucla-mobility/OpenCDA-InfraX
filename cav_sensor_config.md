# CAV sensor configuration

Here is the explanation of CAV sensor configuration. There are three different classic sensor configurations in the yaml file for camera. 



## OPV2V



## NuScenes

![](./figs/nuscenes_config.png)

For more details, please check [nuscenes website](https://www.nuscenes.org/nuscenes?tutorial=nuscenes)

## Tesla

![](./figs/tesla_autopilot-cameras.jpg)

![](./figs/TeslaVision_eight-camera_system.svg)

| Camera                      | Sensor & Resolution                     | Pixel Size    | Focal Length Options                          | Horizontal Field of View (HFOV)                              |
| --------------------------- | --------------------------------------- | ------------- | --------------------------------------------- | ------------------------------------------------------------ |
| **Front Main Cam**          | 1.2 MP (1280 × 960 px)                  | Not published | Wide: ~1.3 mm; Main: ~2.3 mm; Narrow: ~3.2 mm | Wide: ~120°; Main: ~50°; Narrow: ~30°                        |
| **Rear Backup Cam**         | OmniVision OV10635 1 MP (1280 × 800 px) | 4.2 µm        | 2.6 mm (wide), 4.2 mm, 6.0 mm                 | ~104° (2.6 mm); ~65° (4.2 mm); ~45° (6.0 mm)(Typical consumer rear cameras: 120–130°) |
| **Left B-Pillar Repeater**  | 1.2 MP (1280 × 960 px)                  | Not published | Approx. 1.7 mm                                | ~90° (blind spot monitoring)                                 |
| **Right B-Pillar Repeater** | 1.2 MP (1280 × 960 px)                  | Not published | Approx. 1.7 mm                                | ~90° (blind spot monitoring)                                 |
