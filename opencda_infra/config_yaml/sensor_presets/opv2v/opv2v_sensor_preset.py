# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

CAM_CONFIG = {
    "num" : 4 ,
    "visualize": [0,0,0,0],
    "save": [1,1,1,1],
    "frame_rate": 10,
    "custom_enable": False,
    "positions": [
        [2.5, 0, 1.0, 0,0,0],
        [0.0, 0.3, 1.8, 0,100,0],
        [0.0, -0.3, 1.8, 0,-100,0],
        [-2.0, 0.0, 1.5, 0,180,0]
    ],
    "parameters": [
        {"image_size_x": 800, "image_size_y": 600, "fov": 100}
    ] * 4         
}