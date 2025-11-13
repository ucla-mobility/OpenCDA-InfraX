# Quick Start

OpenCDA-infra provides two running modes for researcher to directly use without any modification. You can also create your own scenarios by creating your own configuration yaml files, which will be introduce in our tutorial:

The general command of testing only need:

```shell
# in the root directory 
python scenario_runner.py -s {your_yaml_file_name} --single --record -v --batch
```

## Running Mode

There are two modes to run the scenario code:

- `single` scenario mode
- `batch` scenario mode

**Single Mode**

For `single` scenario mode, you should run the following code: 

```shell
conda activate opencda_infra
# in the root directory 
python scenario_runner.py -s {your_yaml_file_name}
```

- `{your_yaml_file_name}` is where you put your yaml name. For example, your command can be: 

```shell
python scenario_runner.py -s fourway_town10_dense
```

You should be able to see the similar scenario in CARLA: 

![](./figs/example_town10.png)

**Batch Mode**

For `batch` scenario mode, you should run the following code:

```shell
conda activate opencda
# in the root directory 
python scenario_runner.py -s {your_yaml_file_name} --batch
```

- `{your_yaml_file_name}` is where you put your yaml name. For example, your command can be: 


```
python scenario_runner.py -s fourway_town10_dense --batch
```

- To run this code, you need to specify sensor preset files in ` [sensor_presets](./opencda_infra/config_yaml/sensor_presets) ` and the name of preset file should be as same as the `{your_yaml_file_name}`. For example, in `./opencda_infra/config_yaml`, the file structure should be like: 


```shell
.
├── fourway_town10_dense.yaml
└── sensor_presets
    └── fourway_town10_dense.py
```

## Different Test Case

### Four-Way Intersection with Dense Traffic (`fourway_town10_dense`)
This scenario demonstrates a dense multi-vehicle traffic interaction at a four-way intersection in Town10. It evaluates OpenCDA-Infra's capabilities in perception, planning, and coordination under congested conditions. 

By our defination, dense scenario contains around 60 vehicles and 20 pedestrians. Not all cars are displayed here since vehicles are generated on the entire road, which is only partially covered in current horizon.  
**Note:** The video is shown at 20× speed for demonstration.

Key features:
- Complex interaction between multiple ego vehicles and background traffic.
- Lane-changing, yielding, and cooperative behavior modeling.
- Evaluates system robustness under high-density conditions.

![Dense Traffic Four-Way Intersection Demo](figs/fourway_town10_dense_demo.gif)

### Four-Way Intersection with Medium Traffic (`fourway_town10_med`)
This scenario demonstrates a medium multi-vehicle traffic interaction at a four-way intersection in Town10. By our defination, it contains around 40 vehicles and 15 pedestrians. Not all cars are displayed here since vehicles are generated on the entire road, which is only partially covered in current horizon.  
**Note:** The video is shown at 20× speed for demonstration.

![Dense Traffic Four-Way Intersection Demo](figs/fourway_town10_med_demo.gif)
