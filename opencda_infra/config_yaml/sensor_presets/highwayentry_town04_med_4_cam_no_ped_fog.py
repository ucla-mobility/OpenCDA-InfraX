# === Predefined Camera & LiDAR Positions ===
CAMERA_CONFIGS = {
    "c": {
        "num": 4,
        "positions": [
            [-382.681061, 20.622030, 6.6, -15, 7.671605, 0.00],
            [-382.681061, 20.622030, 6.6, -15, -90.997795, 0.00],
            [-382.681061, 20.622030, 6.6, -15, -178.997795, 0.00],
            [-382.681061, 20.622030, 6.6, -15, 86.020454, 0.00]
        ],
        "parameters": [{"image_size_x": 800, "image_size_y": 600, "fov": 100}] * 4,
        "save": [1,1,1,1]
    },
}

LIDAR_CONFIGS = {
    "c": {
        "num": 1,
        "frame_rate": 10,
        "positions": [[-381.697693, 21.863031, 4.601387, 0, 0, 0]],
        "parameters": [
            {"channels": 64, "range": 100.0, "points_per_second": 1280000, 
            "rotation_frequency": 10.0, "upper_fov": 10.0, "lower_fov": -30.0}],
        "save": [1]
    }
}

SUN_ANGLES = {"day": 90, "down": 10, "night": -90}
RANDOM_SEEDs = [0, 5, 10, 15, 20]
