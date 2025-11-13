# -*- coding: utf-8 -*-
"""
Dumping sensor data.
"""

# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import os

import cv2
import open3d as o3d
import numpy as np
import copy
import csv

from opencda_infra.utils.misc import get_speed
from opencda_infra.utils.yaml_utils import save_yaml
import opencda_infra.core.opencda_lib.sensor_transformation as st
from opencda_infra.utils.pcd_utils import LidarProcessor
import time


class DataDumper(object):
    """
    Data dumper class to save data in local disk.

    Parameters
    ----------
    sensor_manager : opencda object
        The perception manager contains rgb camera data and lidar data.

    vehicle_id : int
        The carla.Vehicle id.

    save_time : str
        The timestamp at the beginning of the simulation.

    Attributes
    ----------
    rgb_camera : list
        A list of opencda.CameraSensor that containing all rgb sensor data
        of the managed vehicle.

    lidar ; opencda object
        The lidar manager from perception manager.

    save_parent_folder : str
        The parent folder to save all data related to a specific vehicle.

    count : int
        Used to count how many steps have been executed. We dump data
        every 10 steps.

    """

    def __init__(self,carla_param,
                 sensor_manager,
                 actor_id,
                 save_time,
                 sensor_groups=None):
        """
        sensor_groups: dict
            A dictionary mapping group_id -> {"cam": [...], "lidar": [...]}
            Example:
            {
                1: {"cam": [0,1], "lidar":[0]},
                2: {"cam": [2,3], "lidar":[1]},
                ...
            }
        """
        self.sensor_groups = sensor_groups or {}

        # Build a quick map from camera_index -> group_id
        self.camera_to_group = {}
        self.lidar_to_group = {}
        self.radar_to_group = {}

        for g_id, items in self.sensor_groups.items():
            for cam_idx in items.get("cam", []):
                self.camera_to_group[cam_idx] = g_id
            for lidar_idx in items.get("lidar", []):
                self.lidar_to_group[lidar_idx] = g_id
            for radar_idx in items.get("radar", []):
                self.radar_to_group[radar_idx] = g_id

        self.carla_param = carla_param
        
        # sensor object    
        self.rgb_camera = sensor_manager.rgb_camera
        self.lidar = sensor_manager.lidar
        self.radar = sensor_manager.radar

        # sensor save flag 
        self.camera_save = sensor_manager.camera_save
        self.lidar_save = sensor_manager.lidar_save
        self.radar_save = sensor_manager.radar_save

        self.save_time = save_time
        self.actor_id = actor_id
        self.ignore_frame = 30 # ignore the first 30 frames

        # sensor parameters
        cam_param = sensor_manager.cam_param
        lidar_param = sensor_manager.lidar_param
        radar_param = sensor_manager.radar_param

        # calculate the save frame rate 
        if self.carla_param['frame_rate'] >= cam_param['frame_rate']:
            self.cam_r = int(self.carla_param['frame_rate'] / cam_param['frame_rate'])
        else:
            raise ValueError("Camera frame rate should be less than or equal to the carla frame rate")
        if self.carla_param['frame_rate'] >= lidar_param['frame_rate']:
            self.lidar_r = int(self.carla_param['frame_rate'] / lidar_param['frame_rate'])
        else:
            raise ValueError("LiDAR frame rate should be less than or equal to the carla frame rate")
        
        if self.carla_param['frame_rate'] >= radar_param['frame_rate']:
            self.radar_r = int( self.carla_param['frame_rate'] / radar_param['frame_rate'])
        else:
            raise ValueError("Radar frame rate should be less than or equal to the carla frame rate")

        self.cam_now = None
        self.lidar_now = None 
        self.radar_now = None 

        # Ensure correct save path using new formatted name
        # current_path = os.getcwd()
        # self.save_parent_folder = os.path.join(current_path, "data_dumping", save_time)
        self.save_parent_folder = carla_param['data_dump_path']

        if not os.path.exists(self.save_parent_folder):
            os.makedirs(self.save_parent_folder)
        self.count = 0

    def run_count(self):
        self.count += 1
        print("data dump count:",self.count)
    
    def run_step_cam(self,sensor_manager):

        # self.count += 1
        if self.count <= self.ignore_frame:
            return

        if self.count % self.cam_r != 0:
            self.cam_now = False
            # print("self.count_cam_off:",self.count)
            return
        else:
            self.cam_now = True
            # print("self.count_cam_on:",self.count)

        if sensor_manager.cam_save_flag:
            self.save_rgb_image() 
        else:
            return

    def run_step_lidar(self,sensor_manager):

        if self.count <= self.ignore_frame:
            return
        
        if self.count % self.lidar_r != 0:
            self.lidar_now = False
            # return   
        else:
            self.lidar_now = True

        if sensor_manager.lidar_save_flag:
            self.save_lidar_points()
        else:
            return     

        # self.save_yaml_file(sensor_manager,
        #                     localization_manager)

    def run_step_radar(self,sensor_manager):

        if self.count <= self.ignore_frame:
            return
        
        if self.count % self.radar_r != 0:
            self.radar_now = False
            # return   
        else:
            self.radar_now = True

        if sensor_manager.radar_save_flag:
            self.save_radar_points()
        else:
            return
            
    def run_step_yaml(self,sensor_manager):
        # This function is tested
        if self.count <= self.ignore_frame:
            return
        
        self.save_yaml_file(sensor_manager)

    def save_rgb_image(self):
        """
        Save camera rgb images to disk.
        """
        for (i, camera) in enumerate(self.rgb_camera):
            if self.camera_save[i]:
                group_id = self.camera_to_group.get(i, None)
                if group_id is None:
                    # If not in any group, optionally skip or give it a default group
                    continue
                # Frame and image details
                image = camera.image
                frame = self.count
                image_name = f"{frame:06d}_camera{i}.png"

                # Determine infrastructure folder (-1, -2, etc.)
                infra_folder = f"-{group_id}"
                save_folder = os.path.join(self.save_parent_folder, infra_folder)
                os.makedirs(save_folder, exist_ok=True)

                save_path = os.path.join(save_folder, image_name)
                cv2.imwrite(save_path, image)
                print(f"Saved: {save_path}")
                

    def save_lidar_points(self):
        """
        Save 3D LiDAR points to disk, grouped into infrastructure folders like -1, -2, etc.,
        similar to the organization of camera images.
        """
        for (i, lidar) in enumerate(self.lidar):
            if self.lidar_save[i]:
                group_id = self.lidar_to_group.get(i, None)
                if group_id is None:
                    continue

                # Extract point cloud data
                point_cloud = lidar.data
                point_xyz = point_cloud[:, :-1]
                point_intensity = point_cloud[:, -1]
                
                # Format intensity as RGB-like colors
                point_intensity = np.c_[
                    point_intensity,
                    np.zeros_like(point_intensity),
                    np.zeros_like(point_intensity)
                ]
                
                # Create an Open3D point cloud object
                o3d_pcd = o3d.geometry.PointCloud()
                o3d_pcd.points = o3d.utility.Vector3dVector(point_xyz)
                o3d_pcd.colors = o3d.utility.Vector3dVector(point_intensity)
                
                # Determine infrastructure folder (-1, -2, etc.)
                infra_folder = f"-{group_id}"
                save_folder = os.path.join(self.save_parent_folder, infra_folder)
                
                # Ensure the folder exists
                os.makedirs(save_folder, exist_ok=True)
                
                # Generate the file name and save point cloud
                frame = self.count
                if self.lidar_now:
                    pcd_name = '%06d.pcd' % (frame)
                else:
                    pcd_name = '%06d_internal.pcd' % (frame)
                
                save_path = os.path.join(save_folder, pcd_name)
                o3d.io.write_point_cloud(save_path, o3d_pcd, write_ascii=True)
                
                print(f"Saved: {save_path}")
                    
                # time.sleep(0.01)

    def _get_radar_points(self,radar_data):
        radar_points = []
        for detection in radar_data:
            x = detection.depth * np.cos(detection.altitude) * np.cos(detection.azimuth)
            y = detection.depth * np.cos(detection.altitude) * np.sin(detection.azimuth)
            z = detection.depth * np.sin(detection.altitude)
            radar_points.append([x, y, z])
        
        return radar_points

    def save_radar_points(self):
        for (i, radar) in enumerate(self.radar):
            if self.radar_save[i]:
                group_id = self.radar_to_group.get(i, None)
                if group_id is None:
                    continue
                # Extract point cloud data
                radar_points = radar.data
                radar_raw = radar.raw_data # [depth, azimuth, altitude, v]

                # Check if any data was collected
                if len(radar_points) == 0:
                    print("No radar data collected!")
                    return
                
                # Convert the collected data to a numpy array
                points_np = np.array(radar_points, dtype=np.float64)

                # Create an Open3D point cloud object
                o3d_pcd = o3d.geometry.PointCloud()
                o3d_pcd.points = o3d.utility.Vector3dVector(points_np)
                
                # Determine infrastructure folder (-1, -2, etc.)
                infra_folder = f"-{group_id}"
                save_folder = os.path.join(self.save_parent_folder, infra_folder)
                
                # Ensure the folder exists
                os.makedirs(save_folder, exist_ok=True)
                
                # Generate the file name and save point cloud
                frame = self.count
                if self.radar_now:
                    pcd_name = f'%06d_radar{i}.pcd' % (frame)
                    radar_raw_data_name = f'%06d_radar{i}_raw.csv' % (frame)
                else:
                    pcd_name = f'%06d_internal_radar{i}.pcd' % (frame)
                    radar_raw_data_name = f'%06d_internal_radar{i}_raw.csv' % (frame)
                
                save_path = os.path.join(save_folder, pcd_name)
                save_raw_data_path = os.path.join(save_folder, radar_raw_data_name)
                # o3d.io.write_point_cloud(save_path, o3d_pcd, write_ascii=True)
                o3d.io.write_point_cloud(save_path, o3d_pcd)

                # Save raw radar data to a CSV file
                with open(save_raw_data_path, 'w', newline='') as csvfile:
                    csvwriter = csv.writer(csvfile)
                    csvwriter.writerow(["depth", "azimuth", "altitude", "velocity"])
                    for row in radar_raw:
                        csvwriter.writerow(row)
                
                print(f"Saved: {save_path}") 
                print(f"Saved raw radar data: {save_raw_data_path}") 

    # Explicit mappings for every known vehicle blueprint
    FULL_NAME_MAPPING = {
        # Cars
        "vehicle.tesla.model3": "car",
        "vehicle.audi.a2": "car",
        "vehicle.audi.tt": "car",
        "vehicle.bmw.grandtourer": "car",
        "vehicle.chevrolet.impala": "car",
        "vehicle.citroen.c3": "car",
        "vehicle.dodge.charger_police": "car",
        "vehicle.dodge.charger_police_2020": "car",
        "vehicle.dodge.charger_2020": "car",
        "vehicle.ford.mustang": "car",
        "vehicle.honda.civic": "car",
        "vehicle.jeep.wrangler_rubicon": "car",
        "vehicle.lincoln.mkz_2017": "car",
        "vehicle.lincoln.mkz_2020": "car",
        "vehicle.mercedes.coupe": "car",
        "vehicle.mercedes.coupe_2020": "car",
        "vehicle.mini.cooper_s": "car",
        "vehicle.mustang.mustang": "car",
        "vehicle.nissan.micra": "car",
        "vehicle.nissan.patrol": "car",
        "vehicle.seat.leon": "car",
        "vehicle.toyota.prius": "car",
        "vehicle.volvo.s90": "car",

        # Trucks
        "vehicle.tesla.cybertruck": "truck",
        # "vehicle.carlamotors.firetruck": "truck",
        "vehicle.ford.ambulance": "truck",
        "vehicle.mercedes.sprinter": "truck",
        "vehicle.volkswagen.t2": "truck",
        "vehicle.carlamotors.carlacola": "truck",

        # Buses
        "vehicle.mitsubishi.fusorosa": "bus",

        # Cyclists
        "vehicle.bh.crossbike": "cyclist",
        "vehicle.diamondback.century": "cyclist",
        "vehicle.gazelle.omafiets": "cyclist",
        "vehicle.harley-davidson.low_rider": "cyclist",
        "vehicle.kawasaki.ninja": "cyclist",

        # Pedestrians
        "walker.pedestrian.0001": "pedestrian",
        "walker.pedestrian.0002": "pedestrian",
        "walker.pedestrian.0010": "pedestrian",
        "walker.pedestrian.0011": "pedestrian",
        "walker.pedestrian.0014": "pedestrian",
        "walker.pedestrian.0016": "pedestrian",
        "walker.pedestrian.0026": "pedestrian",
        "walker.pedestrian.0030": "pedestrian",
        "walker.pedestrian.0032": "pedestrian",
        "walker.pedestrian.0034": "pedestrian",
        "walker.pedestrian.0035": "pedestrian",
        "walker.pedestrian.0037": "pedestrian",
    }

    @classmethod
    def get_vehicle_type(cls, type_id):
        """
        Map a specific vehicle identifier to its broader category.

        Parameters
        ----------
        type_id : str
            The full blueprint identifier (e.g., 'vehicle.tesla.model3').

        Returns
        -------
        str
            The broader category (e.g., 'car', 'truck', 'bus', 'cyclist', 'pedestrian').

        Raises
        ------
        ValueError
            If the vehicle type is not found in FULL_NAME_MAPPING.
        """
        if type_id in cls.FULL_NAME_MAPPING:
            return cls.FULL_NAME_MAPPING[type_id]
        else:
            print(f"⚠️ WARNING: Unknown blueprint '{type_id}' encountered. Please update FULL_NAME_MAPPING!")
            raise ValueError(f"Unknown vehicle blueprint: {type_id}")

    
    def fix_cyclist_width(self, veh_data):
        """
        Adjust the width (extent[0]) of known cyclists to a fixed value 
        derived from your bounding box measurements.
        """
        # Map each cyclist blueprint name to its known width
        CYCLIST_WIDTH_MAP = {
            "vehicle.harley-davidson.low_rider": 0.38183942437,
            "vehicle.kawasaki.ninja": 0.40128993988,
            "vehicle.bh.crossbike": 0.42962872982,
            "vehicle.diamondback.century": 0.18625812232,
            "vehicle.gazelle.omafiets": 0.16446444392
        }

        name = veh_data["name"]  # e.g. 'vehicle.harley-davidson.low_rider'
        # If the name matches one of our known cyclists, override extent[0]
        if name in CYCLIST_WIDTH_MAP:
            new_width = CYCLIST_WIDTH_MAP[name]
            veh_data["extent"][1] = new_width

        return veh_data


    def save_yaml_file(self, sensor_manager):
        """
        Save objects positions/speed, true ego position, predicted ego position,
        sensor transformations, grouped by 4 cameras in folders (-1, -2, etc.).

        Parameters
        ----------
        sensor_manager : opencda object
            OpenCDA perception manager.
        """
        if self.count <= self.ignore_frame:
            return

        # Frame and folder naming
        frame = self.count

        # dump obstacle vehicles first
        objects = sensor_manager.objects

        # Iterate over camera groups:
        for group_id, group_sensors in self.sensor_groups.items():
            dump_yml = {}
            dump_yml["RSU"] = True

            # -------------------------------------------------
            # Gather all LiDAR poses
            # -------------------------------------------------

            # Initialize lidar_pose with None so we can check later
            lidar_pose = None
            lidar_indices = group_sensors.get("lidar", [])
            cam_indices = group_sensors.get("cam", [])

            # If we have at least one LiDAR, use the first LiDAR's transform
            if lidar_indices:
                primary_lidar_idx = lidar_indices[0]
                if primary_lidar_idx < len(self.lidar):
                    lidar_tf = self.lidar[primary_lidar_idx].sensor.get_transform()
                    lidar_pose = [
                        lidar_tf.location.x,
                        lidar_tf.location.y,
                        lidar_tf.location.z,
                        lidar_tf.rotation.roll,
                        lidar_tf.rotation.yaw,
                        lidar_tf.rotation.pitch,
                    ]

            # If NO LiDAR exists, use the first camera's transform instead
            if lidar_pose is None and cam_indices:
                first_cam_idx = cam_indices[0]
                if first_cam_idx < len(self.rgb_camera):
                    cam_tf = self.rgb_camera[first_cam_idx].sensor.get_transform()
                    lidar_pose = [
                        cam_tf.location.x,
                        cam_tf.location.y,
                        cam_tf.location.z,
                        0,  # roll
                        0,  # yaw
                        0,  # pitch
                    ]

            # If neither LiDAR nor Camera exists, set a proper warning or default
            if lidar_pose is None:
                print(f"Warning: No LiDAR or Camera found for group {group_id}. Setting lidar_pose to a default value.")
                lidar_pose = [0, 0, 0, 0, 0, 0]  # Default case, but should ideally never happen

            # Assign the computed lidar_pose
            lidar_key = f"lidar_pose"
            dump_yml[lidar_key] = lidar_pose

            # -------------------------------------------------
            # Gather all ego
            # -------------------------------------------------

            dump_yml["true_ego_pos"] = lidar_pose
            dump_yml["predicted_ego_pos"] = lidar_pose
            dump_yml["ego_speed"] = 0.0

            # -------------------------------------------------
            # 2) Gather all camera poses
            # -------------------------------------------------
            # lowest_camera_idx = min(cam_indices) if cam_indices else None  

            for cam_idx in cam_indices:
                if cam_idx < len(self.rgb_camera):
                    camera = self.rgb_camera[cam_idx]
                    camera_transformation = camera.sensor.get_transform()
                    cords = [
                        camera_transformation.location.x,
                        camera_transformation.location.y,
                        camera_transformation.location.z,
                        camera_transformation.rotation.roll,
                        camera_transformation.rotation.yaw,
                        camera_transformation.rotation.pitch,
                    ]
                    
                    # Intrinsic
                    camera_intrinsic = st.get_camera_intrinsic(camera.sensor)
                    camera_intrinsic = self.matrix2list(camera_intrinsic)
                    
                    # Extrinsic: lidar->camera
                    lidar_indices = group_sensors.get("lidar", [])
                    if lidar_indices:
                        primary_lidar_idx = lidar_indices[0]
                        lidar_tf = self.lidar[primary_lidar_idx].sensor.get_transform()
                        lidar2world = st.x_to_world_transformation(lidar_tf)
                        camera2world = st.x_to_world_transformation(camera_transformation)
                        world2camera = np.linalg.inv(camera2world)
                        lidar2camera = np.dot(world2camera, lidar2world)
                    else:
                        class _DummyTransform:
                            def __init__(self, loc, rot):
                                self.location = loc
                                self.rotation = rot
                        dummy_lidar_tf = _DummyTransform(
                            loc=type("loc", (), {"x": lidar_pose[0], "y": lidar_pose[1], "z": lidar_pose[2]}),
                            rot=type("rot", (), {"roll": lidar_pose[3], "yaw": lidar_pose[4], "pitch": lidar_pose[5]}),
                        )
                        lidar2world = st.x_to_world_transformation(dummy_lidar_tf)
                        camera2world = st.x_to_world_transformation(camera_transformation)
                        world2camera = np.linalg.inv(camera2world)
                        lidar2camera = np.dot(world2camera, lidar2world)

                    lidar2camera = self.matrix2list(lidar2camera)
                    
                    cam_key = f"camera{cam_idx}"
                    dump_yml[cam_key] = {
                        "cords": cords,
                        "intrinsic": camera_intrinsic,
                        "extrinsic": lidar2camera
                    }
        
            # -------------------------------------------------
            # 3) Gather all Radar poses
            # -------------------------------------------------
            radar_indices = group_sensors.get("radar", [])
            for r_idx in radar_indices:
                if r_idx < len(self.radar):
                    radar_tf = self.radar[r_idx].sensor.get_transform()
                    cords = [
                        radar_tf.location.x,
                        radar_tf.location.y,
                        radar_tf.location.z,
                        radar_tf.rotation.roll,
                        radar_tf.rotation.yaw,
                        radar_tf.rotation.pitch,
                    ]
                    radar_key = f"radar_pose"
                    dump_yml[radar_key] = cords

            # -------------------------------------------------
            # 4) Vehicles, cyclists, pedestrians
            # -------------------------------------------------
            vehicle_dict = {}
            cyclist_dict = {}
            truck_dict = {}
            pedestrian_dict = {}

            # vehicles
            vehicle_list = objects["vehicles"]
            for veh in vehicle_list:
                veh_carla_id = veh.carla_id
                veh_pos = veh.get_transform()
                veh_bbx = veh.bounding_box
                veh_speed = get_speed(veh)
                obj_type = self.get_vehicle_type(veh.type_id)

                veh_data = {
                    "location": [
                        veh_pos.location.x,
                        veh_pos.location.y,
                        veh_pos.location.z,
                    ],
                    "center": [
                        veh_bbx.location.x,
                        veh_bbx.location.y,
                        veh_bbx.location.z,
                    ],
                    "angle": [
                        veh_pos.rotation.roll,
                        veh_pos.rotation.yaw,
                        veh_pos.rotation.pitch,
                    ],
                    "extent": [
                        veh_bbx.extent.x,
                        veh_bbx.extent.y,
                        veh_bbx.extent.z,
                    ],
                    "speed": veh_speed,
                    "obj_type": obj_type,
                    "name": veh.type_id,
                }
                
                if obj_type == "cyclist":
                    # Fix the width using our helper function
                    veh_data = self.fix_cyclist_width(veh_data)
                    cyclist_dict[veh_carla_id] = veh_data
                elif obj_type == "truck":
                    truck_dict[veh_carla_id] = veh_data
                else:
                    vehicle_dict[veh_carla_id] = veh_data

            # pedestrians
            pedestrian_list = objects["pedestrians"]
            for ped in pedestrian_list:
                ped_carla_id = ped.carla_id
                ped_pos = ped.get_transform()
                ped_bbx = ped.bounding_box
                ped_speed = get_speed(ped)

                ped_data = {
                    "location": [
                        ped_pos.location.x,
                        ped_pos.location.y,
                        ped_pos.location.z,
                    ],
                    "center": [
                        ped_bbx.location.x,
                        ped_bbx.location.y,
                        ped_bbx.location.z,
                    ],
                    "angle": [
                        ped_pos.rotation.roll,
                        ped_pos.rotation.yaw,
                        ped_pos.rotation.pitch,
                    ],
                    "extent": [
                        ped_bbx.extent.x,
                        ped_bbx.extent.y,
                        ped_bbx.extent.z,
                    ],
                    "speed": ped_speed,
                    "obj_type": "pedestrian",
                    "ped_name": ped.type_id,
                }
                pedestrian_dict[ped_carla_id] = ped_data

            # Insert them in the final desired order
            if vehicle_dict:
                dump_yml["cars"] = vehicle_dict
            if cyclist_dict:
                dump_yml["cyclists"] = cyclist_dict
            if pedestrian_dict:
                dump_yml["pedestrians"] = pedestrian_dict
            if truck_dict:
                dump_yml["trucks"] = truck_dict

           # -------------------------------------------------
            # 5) Save the final YAML
            # -------------------------------------------------
            infra_folder = f"-{group_id}"
            save_folder = os.path.join(self.save_parent_folder, infra_folder)
            os.makedirs(save_folder, exist_ok=True)

            yml_name = f"{frame:06d}.yaml"
            save_path = os.path.join(save_folder, yml_name)
            save_yaml(dump_yml, save_path)

            print(f"Saved YAML for group {group_id} to {save_path}")


    def post_process(self):
        """
        Post process the data.
        """
        # TODO: post process the lidar data in self.save_parent_folder
        # 1. read all the pcd files
        # 2. merge them
        # 3. save the merged pcd file
        # 4. delete all the pcd files with internal in the name
        processor = LidarProcessor(save_parent_folder=self.save_parent_folder)
        # Perform post-processing
        processor.post_process()

    @staticmethod
    def matrix2list(matrix):
        """
        To generate readable yaml file, we need to convert the matrix
        to list format.

        Parameters
        ----------
        matrix : np.ndarray
            The extrinsic/intrinsic matrix.

        Returns
        -------
        matrix_list : list
            The matrix represents in list format.
        """

        assert len(matrix.shape) == 2
        return matrix.tolist()