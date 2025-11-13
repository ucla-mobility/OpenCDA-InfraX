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
                 actor_id):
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
        # self.sensor_groups = sensor_groups or {}

        # Build a quick map from camera_index -> group_id
        # self.camera_to_group = {}
        # self.lidar_to_group = {}
        # self.radar_to_group = {}

        # for g_id, items in self.sensor_groups.items():
        #     for cam_idx in items.get("cam", []):
        #         self.camera_to_group[cam_idx] = g_id
        #     for lidar_idx in items.get("lidar", []):
        #         self.lidar_to_group[lidar_idx] = g_id
        #     for radar_idx in items.get("radar", []):
        #         self.radar_to_group[radar_idx] = g_id

        self.carla_param = carla_param
        
        # sensor object    
        self.rgb_camera = sensor_manager.rgb_camera
        self.lidar = sensor_manager.lidar
        self.radar = sensor_manager.radar

        # sensor save flag 
        self.camera_save = sensor_manager.camera_save
        self.lidar_save = sensor_manager.lidar_save
        self.radar_save = sensor_manager.radar_save

        self.actor_id = actor_id
        self.ignore_frame = 30 #! [Hardcode] ignore the first 30 frames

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
            
    def run_step_yaml(self,sensor_manager, 
                      localization_manager):
        # This function is tested
        if self.count <= self.ignore_frame:
            return
        
        self.save_yaml_file(sensor_manager, 
                            localization_manager)

    def save_rgb_image(self):
        """
        Save camera rgb images to disk.
        """
        for (i, camera) in enumerate(self.rgb_camera):
            if self.camera_save[i]:
                # Frame and image details
                image = camera.image
                frame = self.count
                image_name = f"{frame:06d}_camera{i}.png"

                # Determine infrastructure folder (-1, -2, etc.)
                # infra_folder = f"-{group_id}"
                save_folder = os.path.join(self.save_parent_folder, self.actor_id)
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
                # infra_folder = f"-{group_id}"
                save_folder = os.path.join(self.save_parent_folder, self.actor_id)
                
                # Ensure the folder exists
                os.makedirs(save_folder, exist_ok=True)
                
                # Generate the file name and save point cloud
                frame = self.count
                if self.lidar_now:
                    # pcd_name = '%06d_.pcd' % (frame)
                    pcd_name = f"{frame:06d}_lidar{i}.pcd"
                else:
                    # pcd_name = '%06d_internal.pcd' % (frame)
                    pcd_name = f"{frame:06d}_internal_lidar{i}.pcd"
                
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
                # Extract point cloud data
                radar_points = radar.data
                radar_raw = radar.data_raw # [depth, azimuth, altitude, v]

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
                # infra_folder = f"-{group_id}"
                save_folder = os.path.join(self.save_parent_folder, self.actor_id)
                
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


    def save_yaml_file(self, sensor_manager,localization_manager):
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

        # dump obstacle object first
        objects = sensor_manager.objects

        # directory that saves to yaml file
        dump_yml = {}

        # ------------------------------------------------
        # Get the actor id and determine if it's a CAV or RSU
        # ------------------------------------------------
        try:
            
            actor_id = int(self.actor_id)
        except ValueError:
            raise ValueError(f"Actor ID '{actor_id}' is not a valid integer.")

        if actor_id < 0:
            # if actor id is < 0, then it is a RSU(infrastructure)
            dump_yml["RSU"] = True
        else:
            # if actor id is > 0, then it is a CAV
            dump_yml["RSU"] = False

        # print(f"Actor ID type:", type(self.actor_id))
        # -------------------------------------------------
        # Gather ego pos
        # -------------------------------------------------
        predicted_ego_pos = localization_manager.get_ego_pose()
        true_ego_pos = localization_manager.true_ego_pos
        ego_speed = localization_manager.get_ego_speed()

        dump_yml["predicted_ego_pos"] = predicted_ego_pos
        dump_yml.update({'predicted_ego_pos': [
            predicted_ego_pos.location.x,
            predicted_ego_pos.location.y,
            predicted_ego_pos.location.z,
            predicted_ego_pos.rotation.roll,
            predicted_ego_pos.rotation.yaw,
            predicted_ego_pos.rotation.pitch]})
        dump_yml.update({'true_ego_pos': [
            true_ego_pos.location.x,
            true_ego_pos.location.y,
            true_ego_pos.location.z,
            true_ego_pos.rotation.roll,
            true_ego_pos.rotation.yaw,
            true_ego_pos.rotation.pitch]})
        dump_yml.update({'ego_speed':
                        float(ego_speed)})

        # -------------------------------------------------

        # -------------------------------------------------
        # Get the lidar sensor coordinates under world coordinate frame 
        # -------------------------------------------------
        for (i,lidar) in enumerate(self.lidar):
            if self.lidar_save[i]:
                lidar_tf = lidar.sensor.get_transform()
                cords = [
                    lidar_tf.location.x,
                    lidar_tf.location.y,
                    lidar_tf.location.z,
                    lidar_tf.rotation.roll,
                    lidar_tf.rotation.yaw,
                    lidar_tf.rotation.pitch,
                ]
                # dump_yml[f"lidar_pose{i}"] = cords
                dump_yml.update({'lidar_pose%d' % i: cords})

        # ------------------------------------------------- 
        # Get the camera sensor coordinates under world coordinate frame
        # -------------------------------------------------
        print("Hello22l")
        for (i,camera) in enumerate(self.rgb_camera):
            if self.camera_save[i]:
                camera_param = {}
                camera_tf = camera.sensor.get_transform()
                cords = [
                    camera_tf.location.x,
                    camera_tf.location.y,
                    camera_tf.location.z,
                    camera_tf.rotation.roll,
                    camera_tf.rotation.yaw,
                    camera_tf.rotation.pitch,
                ]
                # dump_yml[f"camera{i}"]['cords'] = cords
                camera_param.update({'cords' : cords})
                # dump_yml.update({'camera_pose%d' % i: cords})
            
            # dump intrinsic matrix
            camera_intrinsic = st.get_camera_intrinsic(camera.sensor)
            camera_intrinsic = self.matrix2list(camera_intrinsic)
            # dump_yml[f"camera{i}"]['intrinsic'] = camera_intrinsic
            camera_param.update({'intrinsic' : camera_intrinsic})

            # dump extrinsic matrix to ego
            if self.lidar is not None and len(self.lidar) > 0:
                # Convert camera to lidar extrinsic
                lidar_tf = self.lidar[0].sensor.get_transform()
                lidar2world = st.x_to_world_transformation(lidar_tf)
                camera2world = st.x_to_world_transformation(camera_tf)
                world2camera = np.linalg.inv(camera2world)
                lidar2camera = np.dot(world2camera, lidar2world)
                lidar2camera = self.matrix2list(lidar2camera)
                # dump_yml[f"camera{i}"]['extrinsic'] = lidar2camera
                camera_param.update({'extrinsic' : lidar2camera})
            else:
                # Convert camera to true ego pose extrinsic
                true_ego_tf = localization_manager.true_ego_pos
                ego2world = st.x_to_world_transformation(true_ego_tf)
                camera2world = st.x_to_world_transformation(camera_tf)
                world2camera = np.linalg.inv(camera2world)
                ego2camera = np.dot(world2camera, ego2world)
                ego2camera = self.matrix2list(ego2camera)
                # dump_yml[f"camera{i}"]['extrinsic'] = ego2camera
                camera_param.update({'extrinsic' : ego2camera})

            dump_yml.update({'camera%d' % i: camera_param})    

        # -------------------------------------------------
        # Get the radar sensor coordinates under world coordinate frame
        # -------------------------------------------------

        for (i, radar) in enumerate(self.radar):
            if self.radar_save[i]:
                radar_tf = radar.sensor.get_transform()
                cords = [
                    radar_tf.location.x,
                    radar_tf.location.y,
                    radar_tf.location.z,
                    radar_tf.rotation.roll,
                    radar_tf.rotation.yaw,
                    radar_tf.rotation.pitch,
                ]
                # dump_yml[f"radar_pose{i}"] = cords
                dump_yml.update({'radar_pose%d' % i: cords})
    
        # -------------------------------------------------
        # Get Vehicles, cyclists, pedestrians object 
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
        # Save the final YAML
        # -------------------------------------------------
        save_folder = os.path.join(self.save_parent_folder, self.actor_id)
        os.makedirs(save_folder, exist_ok=True)

        yml_name = f"{frame:06d}.yaml"
        save_path = os.path.join(save_folder, yml_name)
        save_yaml(dump_yml, save_path)

        print(f"Saved YAML for actor {self.actor_id} to {save_path}")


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