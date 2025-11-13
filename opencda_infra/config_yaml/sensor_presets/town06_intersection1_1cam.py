CAMERA_CONFIGS = {
    't' : {
        "num": 1,
        "positions": [
            [651.535583, -12.075410, 10.318821, -16.776268, -178.889740, 0.00]
        ],
        "parameters": [{"image_size_x": 800, "image_size_y": 600, "fov": 100}] * 1,
        "save": [1]
    }
}
LIDAR_CONFIGS = {
    'c' : {
        "num": 1,
        "frame_rate": 10,
        "positions": [
            [651.535583, -12.075410, 10.318821, 0, 0, 0]
        ],
        "parameters": [{"channels": 64, "range": 100.0, "points_per_second": 1000000, 
        "rotation_frequency": 10.0, "upper_fov": 10.0, "lower_fov": -30.0}],
        "save": [1]
    }
}
SUN_ANGLES = {"day": 90}
RANDOM_SEEDs = [4,7,11,12,14,16,19,21,25,26,27,29,32,42,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80]