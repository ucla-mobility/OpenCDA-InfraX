# === Predefined Camera & LiDAR Positions ===
CAMERA_CONFIGS = {
    "c": {
        "num": 4,
        "positions": [
            [-1.657940, 44.028084, 6.8, -30, -1.648743, 0.00],
            [-1.657940, 44.028084, 6.8, -30, 88.351257, 0.00],
            [-1.657940, 44.028084, 6.8, -30, 178.351257, 0.00],
            [-1.657940, 44.028084, 6.8, -30, -91.648743, 0.00]
        ],
        "parameters": [{"image_size_x": 800, "image_size_y": 600, "fov": 100}] * 4,
        "save": [1,1,1,1]
    },
}

LIDAR_CONFIGS = {
    "c": {
        "num": 1,
        "frame_rate": 10,
        "positions": [[-9.20565414428711, 24.526458740234375, 6.652324, 0.00, 0.00, 0.00]],
        "parameters": [
            {"channels": 64, "range": 100.0, "points_per_second": 1280000, 
            "rotation_frequency": 10.0, "upper_fov": 10.0, "lower_fov": -30.0}],
        "save": [1]
    }
}
SUN_ANGLES = {"day": 90, "down": 10, "night": -90}
RANDOM_SEEDs = [0, 5, 10, 15, 20]