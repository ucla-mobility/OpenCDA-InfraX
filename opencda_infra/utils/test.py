# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import os
import carla 
import matplotlib.pyplot as plt

def test1():
    save_time = '2021-08-01-15-00-00'
    vehicle_id = 123
    current_path = os.path.dirname(os.path.realpath(__file__))
    save_parent_folder = \
        os.path.join(current_path,
                    '../../data_dumping',
                    save_time,
                    str(vehicle_id))

    if not os.path.exists(save_parent_folder):
        os.makedirs(save_parent_folder)
        print("{} has been created!".format(save_parent_folder))


    print(current_path)
    print("---")
    print(save_parent_folder)

def visualize_carla_map_new():
    # Connect to the CARLA client
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)

    # Get the current world and map
    world = client.get_world()
    carla_map = world.get_map()

    # Get the town name
    town_name = carla_map.name

    # Extract waypoints and topology information
    waypoints = carla_map.generate_waypoints(distance=2.0)
    topology = carla_map.get_topology()

    # Prepare data containers by lane type and junction
    waypoint_categories = {
        'Driving': {'x': [], 'y': [], 'color': 'red', 'label': 'Driving Lane'},
        'Sidewalk': {'x': [], 'y': [], 'color': 'green', 'label': 'Sidewalk'},
        'Shoulder': {'x': [], 'y': [], 'color': 'orange', 'label': 'Shoulder'},
        'Biking': {'x': [], 'y': [], 'color': 'purple', 'label': 'Bike Lane'},
        'Parking': {'x': [], 'y': [], 'color': 'brown', 'label': 'Parking Lane'},
        'Border': {'x': [], 'y': [], 'color': 'gray', 'label': 'Border'},
        'Other': {'x': [], 'y': [], 'color': 'pink', 'label': 'Other Lanes'},
        'Junction': {'x': [], 'y': [], 'color': 'blue', 'label': 'Junction Area'}
    }

    # A container to group waypoints by lane_id
    lane_id_waypoints = {}

    # Classify waypoints by lane type and lane_id
    for waypoint in waypoints:
        location = waypoint.transform.location
        lane_id = waypoint.lane_id
        road_id = waypoint.road_id  # Optional: For further categorization by road

        # Group waypoints by lane_id
        if lane_id not in lane_id_waypoints:
            lane_id_waypoints[lane_id] = {'x': [], 'y': []}
        
        lane_id_waypoints[lane_id]['x'].append(location.x)
        lane_id_waypoints[lane_id]['y'].append(location.y)

        # Check if waypoint is in a junction
        if waypoint.is_junction:
            waypoint_categories['Junction']['x'].append(location.x)
            waypoint_categories['Junction']['y'].append(location.y)
        else:
            lane_type_str = None
            if waypoint.lane_type == carla.LaneType.Driving:
                lane_type_str = 'Driving'
            elif waypoint.lane_type == carla.LaneType.Sidewalk:
                lane_type_str = 'Sidewalk'
            elif waypoint.lane_type == carla.LaneType.Shoulder:
                lane_type_str = 'Shoulder'
            elif waypoint.lane_type == carla.LaneType.Biking:
                lane_type_str = 'Biking'
            elif waypoint.lane_type == carla.LaneType.Parking:
                lane_type_str = 'Parking'
            elif waypoint.lane_type == carla.LaneType.Border:
                lane_type_str = 'Border'
            else:
                lane_type_str = 'Other'
            
            waypoint_categories[lane_type_str]['x'].append(location.x)
            waypoint_categories[lane_type_str]['y'].append(location.y)

    # Visualize grouped lane_id waypoints
    for lane_id, lane_data in lane_id_waypoints.items():
        plt.scatter(
            lane_data['x'], 
            lane_data['y'], 
            s=5, 
            label=f'Lane ID {lane_id}', 
            alpha=0.6
        )

    # Configure the plot
    plt.title("CARLA Vector Map - " + town_name)
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.legend()
    plt.axis('equal')

    # Display the map
    plt.show()

def visualize_carla_map_by_road_and_lane():
    # Connect to the CARLA client
    client = carla.Client('localhost', 2000)
    client.set_timeout(10.0)

    # Get the current world and map
    world = client.get_world()
    carla_map = world.get_map()

    # Get the town name
    town_name = carla_map.name

    # Extract waypoints and topology information
    waypoints = carla_map.generate_waypoints(distance=2.0)
    topology = carla_map.get_topology()

    # Container to group waypoints by road_id and lane_id
    road_lane_waypoints = {}

    # Classify waypoints by road_id and lane_id
    for waypoint in waypoints:
        location = waypoint.transform.location
        road_id = waypoint.road_id
        lane_id = waypoint.lane_id

        # Group by road_id first
        if road_id not in road_lane_waypoints:
            road_lane_waypoints[road_id] = {}

        # Then group by lane_id within the same road_id
        if lane_id not in road_lane_waypoints[road_id]:
            road_lane_waypoints[road_id][lane_id] = {'x': [], 'y': []}

        # Store waypoint coordinates
        road_lane_waypoints[road_id][lane_id]['x'].append(location.x)
        road_lane_waypoints[road_id][lane_id]['y'].append(location.y)

    # Visualize grouped waypoints
    for road_id, lanes in road_lane_waypoints.items():
        for lane_id, lane_data in lanes.items():
            plt.scatter(
                lane_data['x'],
                lane_data['y'],
                s=5,
                label=f'Road ID {road_id}, Lane ID {lane_id}',
                alpha=0.6
            )

    # Configure the plot
    plt.title("CARLA Vector Map Grouped by Road and Lane - " + town_name)
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.legend()
    plt.axis('equal')

    # Display the map
    plt.show()


if __name__ == "__main__":
    # visualize_carla_map_new()
    visualize_carla_map_by_road_and_lane()