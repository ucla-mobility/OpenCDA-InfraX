import math

def find_sensor_groups(scenario_params, distance_threshold=1.0):
    """
    Read all camera and lidar positions from scenario_params['rsu_list'].
    Group sensors (cameras and lidars) that are within `distance_threshold`
    meters of each other.

    Args:
        scenario_params (dict): Dictionary loaded from the YAML file.
        distance_threshold (float): Distance in meters for grouping sensors.

    Returns:
        dict: A dictionary of the form:
              {
                1: {"cam": [cam_index1, cam_index2],
                    "lidar": [lidar_index1, ...]},
                2: {"cam": [...], "lidar": [...]},
                ...
              }
    """

    # -------------------------------------------------------------------------
    # 1) Gather all camera positions and record them with a tag ("cam")
    # -------------------------------------------------------------------------
    cam_positions = []
    for rsu in scenario_params.get('rsu_list', []):
        sensors_info = rsu.get('sensors', {})
        camera_info = sensors_info.get('cameras', {})
        positions = camera_info.get('positions', [])
        for pos in positions:
            # pos might look like: [x, y, z, pitch, yaw, roll]
            x, y, *_ = pos
            cam_positions.append((x, y))

    # -------------------------------------------------------------------------
    # 2) Gather all lidar positions and record them with a tag ("lidar")
    # -------------------------------------------------------------------------
    lidar_positions = []
    for rsu in scenario_params.get('rsu_list', []):
        sensors_info = rsu.get('sensors', {})
        lidar_info = sensors_info.get('lidars', {})
        positions = lidar_info.get('positions', [])
        for pos in positions:
            x, y, *_ = pos
            lidar_positions.append((x, y))

    # -------------------------------------------------------------------------
    # 3) Combine them in a single list (with type + index)
    #    Example: ("cam", 0, (x0,y0,z0)), ("cam", 1, (x1,y1,z1)), ...
    #             ("lidar", 0, (lx0, ly0, lz0)), ...
    # -------------------------------------------------------------------------
    sensors = []
    # Cameras first
    for i, (x, y) in enumerate(cam_positions):
        sensors.append(("cam", i, (x, y)))
    # Lidars next
    lidar_index_offset = 0  # Each lidar has its own index in the 'lidar' group
    for i, (x, y) in enumerate(lidar_positions):
        sensors.append(("lidar", i, (x, y)))

    # -------------------------------------------------------------------------
    # 4) Build a graph where edges connect sensors < distance_threshold apart
    # -------------------------------------------------------------------------
    def distance_3d(p1, p2):
        return math.sqrt((p1[0] - p2[0])**2 +
                         (p1[1] - p2[1])**2 )

    n = len(sensors)
    adjacency_list = [[] for _ in range(n)]

    for i in range(n):
        for j in range(i + 1, n):
            p1 = sensors[i][2]  # (x, y) for sensor i
            p2 = sensors[j][2]  # (x, y) for sensor j
            if distance_3d(p1, p2) < distance_threshold:
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    # -------------------------------------------------------------------------
    # 5) Find all connected components (groups) via BFS/DFS
    # -------------------------------------------------------------------------
    visited = [False] * n
    groups = []

    def bfs(start_index):
        queue = [start_index]
        visited[start_index] = True
        component = [start_index]

        while queue:
            current = queue.pop()
            for neighbor in adjacency_list[current]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    queue.append(neighbor)
                    component.append(neighbor)
        return component

    for idx in range(n):
        if not visited[idx]:
            comp = bfs(idx)
            groups.append(comp)

    # -------------------------------------------------------------------------
    # 6) Build the output dictionary: group_id -> {"cam": [...], "lidar": [...]}
    # -------------------------------------------------------------------------
    result = {}
    for group_id, comp_indexes in enumerate(groups, start=1):
        cam_indices_in_group = []
        lidar_indices_in_group = []
        for sensor_idx in comp_indexes:
            sensor_type, sensor_original_index, _ = sensors[sensor_idx]
            if sensor_type == "cam":
                cam_indices_in_group.append(sensor_original_index)
            elif sensor_type == "lidar":
                lidar_indices_in_group.append(sensor_original_index)

        result[group_id] = {
            "cam": cam_indices_in_group,
            "lidar": lidar_indices_in_group
        }

    return result

def find_sensor_groups_v2(scenario_params, distance_threshold=1.0):
    """
    Read all camera, lidar, and radar positions from scenario_params['rsu_list'].
    Group sensors (cameras, lidars, and radars) that are within `distance_threshold`
    meters of each other.

    Args:
        scenario_params (dict): Dictionary loaded from the YAML file.
        distance_threshold (float): Distance in meters for grouping sensors.

    Returns:
        dict: A dictionary of the form:
              {
                1: {"cam": [cam_index1, cam_index2],
                    "lidar": [lidar_index1, ...],
                    "radar": [radar_index1, ...]},
                2: {"cam": [...], "lidar": [...], "radar": [...]},
                ...
              }
    """

    # -------------------------------------------------------------------------
    # 1) Gather all camera positions and record them with a tag ("cam")
    # -------------------------------------------------------------------------
    cam_positions = []
    for rsu in scenario_params.get('rsu_list', []):
        sensors_info = rsu.get('sensors', {})
        camera_info = sensors_info.get('cameras', {})
        positions = camera_info.get('positions', [])
        for pos in positions:
            # pos might look like: [x, y, z, pitch, yaw, roll]
            x, y, *_ = pos
            cam_positions.append((x, y))

    # -------------------------------------------------------------------------
    # 2) Gather all lidar positions and record them with a tag ("lidar")
    # -------------------------------------------------------------------------
    lidar_positions = []
    for rsu in scenario_params.get('rsu_list', []):
        sensors_info = rsu.get('sensors', {})
        lidar_info = sensors_info.get('lidars', {})
        positions = lidar_info.get('positions', [])
        for pos in positions:
            x, y, *_ = pos
            lidar_positions.append((x, y))

    # -------------------------------------------------------------------------
    # 3) Gather all radar positions and record them with a tag ("radar")
    # -------------------------------------------------------------------------
    radar_positions = []
    for rsu in scenario_params.get('rsu_list', []):
        sensors_info = rsu.get('sensors', {})
        radar_info = sensors_info.get('radars', {})
        positions = radar_info.get('positions', [])
        for pos in positions:
            x, y, *_ = pos
            radar_positions.append((x, y))

    # -------------------------------------------------------------------------
    # 4) Combine them in a single list (with type + index)
    #    Example: ("cam", 0, (x0,y0)), ("cam", 1, (x1,y1)), ...
    #             ("lidar", 0, (lx0, ly0)), ("radar", 0, (rx0, ry0)), ...
    # -------------------------------------------------------------------------
    sensors = []
    # Cameras first
    for i, (x, y) in enumerate(cam_positions):
        sensors.append(("cam", i, (x, y)))
    # Lidars next
    for i, (x, y) in enumerate(lidar_positions):
        sensors.append(("lidar", i, (x, y)))
    # Radars last
    for i, (x, y) in enumerate(radar_positions):
        sensors.append(("radar", i, (x, y)))

    # -------------------------------------------------------------------------
    # 5) Build a graph where edges connect sensors < distance_threshold apart
    # -------------------------------------------------------------------------
    def distance_3d(p1, p2):
        return math.sqrt((p1[0] - p2[0])**2 +
                         (p1[1] - p2[1])**2)

    n = len(sensors)
    adjacency_list = [[] for _ in range(n)]

    for i in range(n):
        for j in range(i + 1, n):
            p1 = sensors[i][2]  # (x, y) for sensor i
            p2 = sensors[j][2]  # (x, y) for sensor j
            if distance_3d(p1, p2) < distance_threshold:
                adjacency_list[i].append(j)
                adjacency_list[j].append(i)

    # -------------------------------------------------------------------------
    # 6) Find all connected components (groups) via BFS/DFS
    # -------------------------------------------------------------------------
    visited = [False] * n
    groups = []

    def bfs(start_index):
        queue = [start_index]
        visited[start_index] = True
        component = [start_index]

        while queue:
            current = queue.pop()
            for neighbor in adjacency_list[current]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    queue.append(neighbor)
                    component.append(neighbor)
        return component

    for idx in range(n):
        if not visited[idx]:
            comp = bfs(idx)
            groups.append(comp)

    # -------------------------------------------------------------------------
    # 7) Build the output dictionary: group_id -> {"cam": [...], "lidar": [...], "radar": [...]}
    # -------------------------------------------------------------------------
    result = {}
    for group_id, comp_indexes in enumerate(groups, start=1):
        cam_indices_in_group = []
        lidar_indices_in_group = []
        radar_indices_in_group = []
        for sensor_idx in comp_indexes:
            sensor_type, sensor_original_index, _ = sensors[sensor_idx]
            if sensor_type == "cam":
                cam_indices_in_group.append(sensor_original_index)
            elif sensor_type == "lidar":
                lidar_indices_in_group.append(sensor_original_index)
            elif sensor_type == "radar":
                radar_indices_in_group.append(sensor_original_index)

        result[group_id] = {
            "cam": cam_indices_in_group,
            "lidar": lidar_indices_in_group,
            "radar": radar_indices_in_group
        }

    return result