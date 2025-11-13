# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

from opencda_infra.utils.yaml_utils import load_yaml



if __name__ == "__main__":
    config_yaml = 'opencda_infra/config_yaml/test/fourway_2cav_town10_dense_test_infra.yaml'
    scenario_params = load_yaml(config_yaml)

    print(scenario_params['rsu_list']) 
    if scenario_params['rsu_list']:
        print('rsu_list is not empty list zzl')

    if scenario_params['rsu_list'] == [] or scenario_params['rsu_list'] is None:
        print('rsu_list is empty list')
    else:
        print('rsu_list is not empty list')


    rsu_list = []

    if rsu_list:
        print('rsu_list is not empty list')
    else:
        print('rsu_list is empty list')
    
    
