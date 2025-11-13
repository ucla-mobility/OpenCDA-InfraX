# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
from opencda_infra.core.sensor_manager import SensorManager
from opencda_infra.utils.yaml_utils import load_yaml,add_current_time
# from opencda_infra.utils.data_dumper import DataDumper_Old
from opencda_infra.core.common.data_dumper import DataDumper
from opencda_infra.core.common.data_dumper_opv2v import DataDumper_OPV2V
from opencda_infra.core.common.data_dumper_v2xset import DataDumper_V2XSET
from opencda_infra.core.sensing.localization.localization_manager import LocalizationManager    
from opencda_infra.utils.misc import convert_list_to_carla_pos

class IntersectionManager:
    def __init__(self, carla_world, carla_param, yaml_param, data_dump=False):
        self.carla_world = carla_world
        self.intersect_cfg = yaml_param
        self.center_pos = convert_list_to_carla_pos(self.intersect_cfg['center_pos'])
        self.sensor_param = self.intersect_cfg['sensors']
        
        self.sensor_manager = SensorManager(self.carla_world,self.sensor_param)
        self.localization_manager = LocalizationManager()
        self.data_dump = data_dump

        actor_id = yaml_param['id']  # str: Keep actor_id unchanged
        print("FHEWFHEIWEHIFEWHIFEWIFHWE")
        print(actor_id)

        dataset_format = carla_param['dataset'] if 'dataset' in carla_param else 'infra-set'

        print(f"carla_param{carla_param}")

        if self.data_dump:
            if dataset_format == 'opv2v':
                self.data_dumper = DataDumper_OPV2V(
                    carla_param,
                    self.sensor_manager,
                    actor_id
                )
            elif dataset_format == 'v2xset':
                self.data_dumper = DataDumper_V2XSET(
                    carla_param,
                    self.sensor_manager,
                    actor_id
                )
            else:
                self.data_dumper = DataDumper(
                    carla_param,
                    self.sensor_manager,
                    actor_id
                )
            
            self.count = self.data_dumper.count

    def update_info(self):
        """This is no necessary for now"""
        objects = self.sensor_manager.detect(self.center_pos)
        self.localization_manager.localize(self.center_pos)

    def run_step(self):
        # self.sensor_manager.detect(self.center_pos)
        if self.data_dump:
            self.data_dumper.run_count()
            self.data_dumper.run_step_cam(self.sensor_manager)
            self.data_dumper.run_step_lidar(self.sensor_manager)
            self.data_dumper.run_step_radar(self.sensor_manager)
            self.data_dumper.run_step_yaml(self.sensor_manager,self.localization_manager)
            self.count = self.data_dumper.count
    
    def post_process_data_dump(self):
        if self.data_dump:
            self.data_dumper.post_process()

    def destroy(self):
        self.post_process_data_dump()
        self.sensor_manager.destroy()

def test_code():
    """ Example code."""
    try: 
        carla_world = None
        yaml_param = None 
        intersection1 = IntersectionManager(carla_world,yaml_param,data_dump=True)
        while True:
            intersection1.run_step()

    finally:
        intersection1.destory()

if __name__ == "__main__":
    pass
