CAMERA_CONFIGS = {
    "c": {
        "num": 4,
        "positions": [
           [-100.582672, 47.289097, 6.8, -30, -175.964478, 0.00],
           [-100.582672, 47.289097, 6.8, -30, -86.788330, 0.00],
           [-100.582672, 47.289097, 6.8, -30, 97.280281, 0.00],
           [-100.672516, 47.361069, 6.8, -30, 18.305157, 0.00]
        ],
        "parameters": [{"image_size_x": 800, "image_size_y": 600, "fov": 100}] * 4,
        "save": [1,1,1,1]
    },
}

LIDAR_CONFIGS = {
    "c": {
        "num": 1,
        "frame_rate": 10,
        "positions": [[-100.599571, 47.347248, 6.356435, 0, 0, 0]],
        "parameters": [
            {"channels": 64, "range": 100.0, "points_per_second": 1280000, 
            "rotation_frequency": 10.0, "upper_fov": 10.0, "lower_fov": -30.0}],
        "save": [1]
    },
}

SUN_ANGLES = {"day": 90}
RANDOM_SEEDs = [0, 5, 10, 15, 20]