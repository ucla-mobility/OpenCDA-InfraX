# === Predefined Camera & LiDAR Positions ===
CAMERA_CONFIGS = {
    "c": {
        "num": 4,
        "positions": [
            [-53.12083435058594, 19.64590835571289, 5.5, -30, -84.33422088623047, 0],
            [-52.897586822509766, 19.75111961364746, 5.5, -30, 4.106513023376465, 0],
            [-53.033660888671875, 20.281450271606445, 5.5, -30, 90.79829406738281, 0],
            [-53.22309875488281, 19.7467041015625, 5.5, -30, -177.5904541015625, 0]
        ],
        "parameters": [{"image_size_x": 800, "image_size_y": 600, "fov": 100}] * 4,
        "save": [1,1,1,1]
    },
}

LIDAR_CONFIGS = {
    "c": {
        "num": 1,
        "frame_rate": 10,
        "positions": [[-46.734985, 21.328648, 5.663398742675781, 0, 0, 0]],
        "parameters": [
            {"channels": 64, "range": 100.0, "points_per_second": 1280000, 
            "rotation_frequency": 10.0, "upper_fov": 10.0, "lower_fov": -30.0}],
        "save": [1]
    }
}
SUN_ANGLES = {"day": 90, "down": 10, "night": -90}
RANDOM_SEEDs = [0, 5, 10, 15, 20]