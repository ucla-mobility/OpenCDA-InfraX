# -*- coding: utf-8 -*-
"""
It contains several class:
    1) CameraSensor
    2) LidarSensor
    3) RadarSensor
    4) SensorManager:
        The main function is to detect object
        (deactivate_mode or activate_mode)
        and to visualize sensor current scenario.
        There are two modes in detec function. 
        1) deactivate_mode is to retreive object directly from server and visualize it.
        2) activate_mode is to not finished.

"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import cv2
import time
import numpy as np
import open3d as o3d
import weakref
# need to check the following functions
from opencda_infra.core.opencda_lib.static_obstacle import TrafficLight
from opencda_infra.core.opencda_lib.o3d_lidar_libs import o3d_radar_encode, \
                    o3d_visualizer_init, o3d_pointcloud_encode, \
                    o3d_visualizer_show
from opencda_infra.core.opencda_lib.obstacle_vehicle import ObstacleVehicle
from opencda_infra.config_yaml.sensor_presets.opv2v.opv2v_sensor_preset import CAM_CONFIG as OPV2V_CAM_CONFIG
# ==============================================================================
# -- CameraSensor --------------------------------------------------------------
# ==============================================================================

class CameraSensor:
    def __init__(self, world, sensor_param, index, attached):
        self.sensor_param = sensor_param
        self.world = world
        self.index = index 
        self.attached = attached

        self.image = None
        self.timstamp = None
        self.frame = 0

        self.sensor  = self.init_rgb_camera()

    def init_rgb_camera(self):
        print("This is init_rgb_camera")
        if self.sensor_param['custom_enable'] == True:
            print("Get camera data from custom sensors")
        else:
            if 'classic_config' in self.sensor_param:  # compatible with old infra-based version
                classic_config = self.sensor_param['classic_config']
                if classic_config['activate'] == True:
                    #! TODO: need to add classic sensor configuration
                    print("Activate classic camera sensor configuration")
                    raise NotImplementedError("Classic camera sensor configuration is not yet implemented.")
                else: 
                    print("Get camera sensor configuration from parameters.111")
                    camera_bp = self.world.get_blueprint_library().find('sensor.camera.rgb')
                    camera_pos = self.sensor_param['positions'][self.index]
                    camera_param = self.sensor_param['parameters'][self.index]
                    print(camera_param)
                    for key in camera_param:
                        camera_bp.set_attribute(key, str(camera_param[key]))
                    
                    # Set sensor tick based on frame rate
                    if 'frame_rate' in camera_param:
                        sensor_tick = 1.0 / float(camera_param['frame_rate'])
                        camera_bp.set_attribute('sensor_tick', str(sensor_tick))
                        print(f"Setting camera {self.index} sensor_tick to {sensor_tick}")

                    transform = carla.Transform(carla.Location(x=camera_pos[0], y=camera_pos[1], z=camera_pos[2]), \
                                                carla.Rotation(pitch=camera_pos[3], yaw=camera_pos[4], roll=camera_pos[5]))

            else:
                print("Get camera sensor configuration from parameters.")
                camera_bp = self.world.get_blueprint_library().find('sensor.camera.rgb')
                camera_pos = self.sensor_param['positions'][self.index]
                camera_param = self.sensor_param['parameters'][self.index]
                for key in camera_param:
                    camera_bp.set_attribute(key, str(camera_param[key]))
           
                transform = carla.Transform(carla.Location(x=camera_pos[0], y=camera_pos[1], z=camera_pos[2]), \
                                            carla.Rotation(pitch=camera_pos[3], yaw=camera_pos[4], roll=camera_pos[5]))
            print("-----")
            camera = self.world.spawn_actor(camera_bp, transform, attach_to=self.attached)
            weak_self = weakref.ref(self)
            camera.listen(
                lambda event: CameraSensor._on_rgb_image_event(
                    weak_self, event))

        return camera
    
    @staticmethod
    def _on_rgb_image_event(weak_self, event):
        """CAMERA  method"""
        self = weak_self()
        if not self:
            return
        # camera attributes
        image_width = int(self.sensor.attributes['image_size_x'])
        image_height = int(self.sensor.attributes['image_size_y'])

        image = np.array(event.raw_data)
        image = image.reshape((image_height, image_width, 4))
        # we need to remove the alpha channel
        image = image[:, :, :3]

        self.image = image
        self.frame = event.frame
        self.timestamp = event.timestamp

# ==============================================================================
# -- LidarSensor ---------------------------------------------------------------
# ==============================================================================
        
class LidarSensor:
    def __init__(self, world, sensor_param, index, attached):
        self.sensor_param = sensor_param
        self.world = world
        self.index = index 
        self.attached = attached

        # lidar data
        self.data = None
        self.timestamp = None
        self.frame = 0
        # open3d point cloud object
        self.o3d_pointcloud = o3d.geometry.PointCloud()

        self.sensor = self.init_lidar()
    
    def init_lidar(self):
        if self.sensor_param['custom_enable'] == True:
            print("Get lidar data from custom sensors")
        else:
            lidar_bp = self.world.get_blueprint_library().find('sensor.lidar.ray_cast')
            lidar_pos = self.sensor_param['positions'][self.index]
            lidar_param  = self.sensor_param['parameters'][self.index]

            use_recommand = False
            if use_recommand:
                lidar_bp.set_attribute('dropoff_general_rate', lidar_bp.get_attribute('dropoff_general_rate').recommended_values[0])
                lidar_bp.set_attribute('dropoff_intensity_limit', lidar_bp.get_attribute('dropoff_intensity_limit').recommended_values[0])
                lidar_bp.set_attribute('dropoff_zero_intensdeactivate_modeity', lidar_bp.get_attribute('dropoff_zero_intensity').recommended_values[0])

            for key in lidar_param :
                lidar_bp.set_attribute(key, str(lidar_param[key]))

            transform = carla.Transform(carla.Location(x=lidar_pos[0], y=lidar_pos[1], z=lidar_pos[2]), \
                                            carla.Rotation(pitch=lidar_pos[3], yaw=lidar_pos[4], roll=lidar_pos[5]))
            
            lidar = self.world.spawn_actor(lidar_bp, transform, attach_to=self.attached)

            weak_self = weakref.ref(self)
            lidar.listen(
                lambda event: LidarSensor._on_data_event(
                    weak_self, event))
        return lidar

    @staticmethod
    def _on_data_event(weak_self, event):
        """Lidar  method"""
        self = weak_self()
        if not self:
            return

        # retrieve the raw lidar data and reshape to (N, 4)
        data = np.copy(np.frombuffer(event.raw_data, dtype=np.dtype('f4')))
        # (x, y, z, intensity)
        data = np.reshape(data, (int(data.shape[0] / 4), 4))

        self.data = data
        self.frame = event.frame
        self.timestamp = event.timestamp

# ==============================================================================
# -- RadarSensor ---------------------------------------------------------------
# ==============================================================================

# need to test        
class RadarSensor:
    def __init__(self, world, sensor_param, index, attached):
        self.sensor_param = sensor_param
        self.world = world
        self.index = index 
        self.attached = attached

        # radar data
        self.data = None
        self.timestamp = None
        self.frame = 0
        # open3d point cloud object
        self.o3d_pointcloud = o3d.geometry.PointCloud()

        self.sensor = self.init_radar()
    
    def init_radar(self):
        if self.sensor_param['custom_enable'] == True:
            print("Get radar data from custom sensors")
        else:
            radar_bp = self.world.get_blueprint_library().find('sensor.other.radar')
            radar_pos = self.sensor_param['positions'][self.index]
            radar_param = self.sensor_param['parameters'][self.index]
            for key in radar_param :
                radar_bp.set_attribute(key, str(radar_param[key]))

            transform = carla.Transform(carla.Location(x=radar_pos[0], y=radar_pos[1], z=radar_pos[2]), \
                                            carla.Rotation(pitch=radar_pos[3], yaw=radar_pos[4], roll=radar_pos[5]))
            
            radar = self.world.spawn_actor(radar_bp, transform, attach_to=self.attached)

            weak_self = weakref.ref(self)
            radar.listen(
                lambda event: RadarSensor._on_data_event(
                    weak_self, event))
        return radar
    
    @staticmethod
    def _on_data_event_old(weak_self, event):
        """Radar  method"""
        self = weak_self()
        if not self:
            return
        
        points = np.frombuffer(event.raw_data, dtype=np.dtype('f4'))
        points = np.reshape(points, (len(event), 3))

        self.data = points
        self.frame = event.frame
        self.timestamp = event.timestamp

    @staticmethod
    def _on_data_event(weak_self, event):
        self = weak_self()
        if not self:
            return
        radar_points = []
        radar_raw = []
        for detection in event:
            # CARLA radar detection data includes:
            # detection.depth: target distance (meters)
            # detection.azimuth: horizontal angle (radians)
            # detection.altitude: vertical angle (radians)
            # detection.velocity: relative velocity (not used here)
            # Convert polar coordinates to Cartesian coordinates:
            # x = depth * cos(altitude) * cos(azimuth)
            # y = depth * cos(altitude) * sin(azimuth)
            # z = depth * sin(altitude)
            depth = detection.depth
            azimuth = detection.azimuth
            altitude = detection.altitude
            # Convert from polar to Cartesian coordinates (assuming sensor coordinate system)
            x = depth * np.cos(altitude) * np.cos(azimuth)
            y = depth * np.cos(altitude) * np.sin(azimuth)
            z = depth * np.sin(altitude)
            v = detection.velocity            
            # x = detection.depth * np.cos(detection.altitude) * np.cos(detection.azimuth)
            # y = detection.depth * np.cos(detection.altitude) * np.sin(detection.azimuth)
            # z = detection.depth * np.sin(detection.altitude)
            radar_points.append([x, y, z])
            radar_raw.append([depth, azimuth, altitude, v])

        self.data = radar_points  # or save event directly
        self.data_raw = radar_raw
        self.frame = event.frame
        self.timestamp = event.timestamp       
        
# ==============================================================================
# -- Sensor Manager ------------------------------------------------------------
# ==============================================================================

class SensorManager:
    def __init__(self,carla_world, sensor_param,
                    attached_object = None, actor_id = 'DefaultActor'):
        print("This is sensor manager")
        self.world = carla_world
        self.sensor_param = sensor_param

        self.actor_id = actor_id

        #! TODO: if such parameter is not set, we need to deal with it.
        self.cam_param = sensor_param['cameras']
        self.lidar_param = sensor_param['lidars']
        self.radar_param = sensor_param['radars']
        # index of camera/lidar that needs to be visuzlized and save
        # type: int or list
        self.camera_vis = self.cam_param['visualize']  
        self.lidar_vis = self.lidar_param['visualize'] 
        self.radar_vis = self.radar_param['visualize']
        
        self.cam_vis_flag = self._check_var(self.camera_vis)
        self.lidar_vis_flag = self._check_var(self.lidar_vis)
        self.radar_vis_flag = self._check_var(self.radar_vis)

        self.cam_num = self.cam_param['num']
        self.lidar_num = self.lidar_param['num']
        self.radar_num = self.radar_param['num']
        
        # index of camere/lidar that needs to save 
        self.camera_save = self.cam_param['save']
        self.lidar_save = self.lidar_param['save'] 
        self.radar_save = self.radar_param['save']

        self.cam_save_flag = self._check_var(self.camera_save)
        self.lidar_save_flag = self._check_var(self.lidar_save)
        self.radar_save_flag = self._check_var(self.radar_save)
        
        self._check_param(self.cam_num,self.cam_param,"cam") # ignore if using camera preconfig?
        self._check_param(self.lidar_num,self.lidar_param,"lidar")
        self._check_param(self.radar_num,self.radar_param,"radar")

        self.activate = False # default: False, retrive from server
        self.veh_thresh = 150
        self.ped_thresh = 150
        self.traffic_light_thresh = 50

        if self.cam_vis_flag or self.cam_save_flag:
            self.rgb_camera = []
            
            # Check if using classic camera sensor configuration
            if 'classic_config' in self.cam_param:  # compatible with old infra-based version
                classic_config = self.cam_param['classic_config']
                if classic_config['activate'] == True:
                    print("Activate classic camera sensor configuration")
                    config_name = classic_config['config_name']

                    if config_name == 'opv2v':
                        print("Use opv2v camera sensor configuration")
                        self.cam_param = OPV2V_CAM_CONFIG
                        self.cam_num = self.cam_param['num']
                        self.camera_save = self.cam_param['save']
                        self.camera_vis = self.cam_param['visualize']
                    elif config_name == 'nuscenes':
                        #! TODO: need to add nuscenes sensor configuration
                        raise NotImplementedError("Nuscenes camera sensor configuration is not yet implemented.")
                    elif config_name == 'tesla':
                        #! TODO: need to add tesla sensor configuration
                        raise NotImplementedError("Tesla camera sensor configuration is not yet implemented.")
                    else:
                        raise ValueError(f"Unsupported camera sensor configuration: {config_name}")
                    
            for i in range(self.cam_num):
                self.rgb_camera.append(
                    CameraSensor(self.world, self.cam_param, i, attached_object)
                )
                print(f"camera {i}")
        else:
            self.rgb_camera = None
            print("no camera generated!")

        if self.cam_vis_flag:
            # True: resize based on original image size 
            # False: resize based on specific size
            self.image_scale_yes = False 
            if not self.image_scale_yes:
                self.vis_resize_width = 400
                self.vis_resize_height = 300

        print("start lidar")
        if self.lidar_vis_flag or self.lidar_save_flag:
            self.lidar = []
            self.o3d_vis = []
            for i in range(self.lidar_num):
                self.lidar.append(LidarSensor(self.world,
                                         self.lidar_param,
                                         i,
                                         attached_object)
                )
            
                if self.lidar_vis_flag and i in self.lidar_vis:
                    o3d_vis = o3d_visualizer_init("Actor:%s_%s" % (self.actor_id, i))
                    self.o3d_vis.append(o3d_vis)
        else:
            self.lidar= None
            self.o3d_vis = None
            print("no lidar generated!")
        
        print("start radar")
        
        if self.radar_vis_flag or self.radar_save_flag:
            self.radar = []
            self.o3d_vis_radar = []
            for i in range(self.radar_num):
                self.radar.append(RadarSensor(self.world,
                                         self.radar_param,
                                         i,
                                         attached_object)
                )
                if self.radar_vis_flag and i in self.radar_vis:
                    o3d_vis_radar = o3d_visualizer_init("Actor:%s_%s" % (self.actor_id, i+100))
                    self.o3d_vis_radar.append(o3d_vis_radar)
        else:
            self.radar = None
            self.o3d_vis_radar = None
            
        # count how many steps have been passed
        self.count = 0
        # center pose
        self.center_pos = None

        # the dictionary contains all objects
        self.objects = {}
        print("sensor manager initialized finished")
    def init_param(self):
        #! TODO: need to check the parameters and see if they are none.
        pass
    def _check_param(self,num,sensor_param,sensor_type):
        if num != len(sensor_param['positions']):
            raise ValueError(f"{sensor_type}: The number of sensor positions doesn't match the number of sensors.")

    def _check_vis_save(self,num,save):
        if num != len(save):
            raise ValueError("The number of save_index doesn't match the number of sensors.")

    def _check_var(self,var):
        if type(var) == list:
            return True
        else:
            return False
    
    def dist(self, a):
        """
        A fast method to retrieve the obstacle distance the center
        pose from the server directly.

        Parameters
        ----------
        a : carla.actor
            The obstacle vehicle.

        Returns
        -------
        distance : float
            The distance between center and the target actor.
        """
        return a.get_location().distance(self.center_pos.location)

    def detect(self,center_pos):
        self.center_pos = center_pos 

        objects = {'vehicles': [],
                   'pedestrians': [],
                   'traffic_lights': []}
        
        if not self.activate:
            objects = self.deactivate_mode(objects)
        else:
            objects = self.activate_mode(objects)

        self.count += 1

        return objects 

    def deactivate_mode(self,objects):
        
        thresh1 = self.veh_thresh
        thresh2 = self.ped_thresh

        # tested
        vehicle_list = self.actor_filter("vehicle",thresh1)
        pedestrian_list = self.actor_filter("pedestrian",thresh2)

        # print(pedestrian_list)

        # print("vehicle_list:",vehicle_list)
        # print("pedestrian_list:",pedestrian_list)
        # print("---")

        if self.lidar:
            vehicle_list = [
                ObstacleVehicle(
                    None,
                    None,
                    v,
                    self.lidar[0].sensor) for v in vehicle_list]

        if self.lidar:
            pedestrian_list = [
                ObstacleVehicle(
                    None,
                    None,
                    v,
                    self.lidar[0].sensor) for v in pedestrian_list]
            
        objects.update({'vehicles': vehicle_list})
        objects.update({'pedestrians': pedestrian_list})

        # visualize camera data
        if self.cam_vis_flag:
            while self.rgb_camera[0].image is None:
                continue

            for (i,rgb_camera) in enumerate(self.rgb_camera):
                # we only visualize index in self.cam_vis
                if i in self.camera_vis:
                    rgb_image = np.array(rgb_camera.image)
                    # draw the ground truth bbx on the camera image
                    # rgb_image = self.visualize_3d_bbx_front_camera(objects,
                    #                                             rgb_image,
                    #                                             i)
                    # add some image information to the image
                    height, width, _ = rgb_image.shape
                    if self.image_scale_yes: 
                        # resize to make it fittable to the screen
                        # This is based on the image original size
                        rgb_image = cv2.resize(rgb_image, (0, 0), fx=0.4, fy=0.4)
                    else:
                        # Resize the image to a specific size
                        # This is based on the resize size
                        rgb_image = cv2.resize(rgb_image, (self.vis_resize_width, self.vis_resize_height))
                        # print("resized images")


                    resolution_text = "Resolution: {}x{}".format(width, height)
                    cv2.putText(rgb_image, resolution_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                    # show image using cv2
                    cv2.imshow(
                        'Actor%s-%s camera, perception deactivated' %
                        (self.actor_id,i), rgb_image)
                    cv2.waitKey(1)

        # visualize lidar data
        if self.lidar_vis_flag:
            while self.lidar[0].data is None:
                continue

            for (i,lidar) in enumerate(self.lidar):
                # we only visualize index in self.lidar_vis
                
                if i in self.lidar_vis:
                    my_o3d_vis = self.o3d_vis[i]
                    o3d_pointcloud_encode(lidar.data, lidar.o3d_pointcloud)
                    # render the raw lidar
                    # here is the bug: 
                    # AttributeError: 'Vehicle' object has no attribute 'o3d_bbx' 
                    # fixing the bug in o3d_visualizer_show

                    o3d_visualizer_show(
                        my_o3d_vis,
                        self.count,
                        lidar.o3d_pointcloud,
                        objects)

        # visualize radar data
        if self.radar_vis_flag:
            while self.radar[0].data is None:
                continue

            for (i, radar) in enumerate(self.radar):
                # we only visualize index in self.radar_vis
                if i in self.radar_vis:
                    my_o3d_vis_radar = self.o3d_vis_radar[i]
                    o3d_radar_encode(radar.data, radar.o3d_pointcloud)
                    # render the raw lidar
                    o3d_visualizer_show(
                        my_o3d_vis_radar,
                        self.count,
                        radar.o3d_pointcloud,
                        objects)
                            
        # add static object: traffic light (Tested)
        objects = self.retrieve_traffic_lights(objects)

        # update objects here by acquiring information 
        # directly from server.
        self.objects = objects

        # print(self.objects)
        # print('---')
        return objects 
    
    def activate_mode(self,objects):
        # not finish 
        raise ValueError("activate_mode is not yet finished.")
        return objects 
    
    def actor_filter(self,actor_name,thresh):
        """Tested"""
        world = self.world
        actor_list = None
        if actor_name == "vehicle":
            actor_list = world.get_actors().filter("*vehicle*")
            actor_list = [v for v in actor_list if self.dist(v) < thresh]
        elif actor_name == "pedestrian":
            # actor_list = world.get_actors().filter("*walker*")
            actor_list = world.get_actors().filter("walker.pedestrian.*")
            # Exclude AI walker controllers by filtering out actors whose type_id starts with 'controller.'
            actor_list = [v for v in actor_list if not v.type_id.startswith('controller.')]
            actor_list = [v for v in actor_list if self.dist(v) < thresh]
        else:
            raise ValueError("actor type doesn't support!")

        return actor_list 
    
    def visualize_3d_bbx_in_camera(self,objects,rgb_image,i):
        # not finish
        return rgb_image 
    
    def retrieve_traffic_lights(self, objects):
        """Not fully tested"""
        """
        Retrieve the traffic lights nearby from the server  directly.
        Next version may consider add traffic light detection module.

        Parameters
        ----------
        objects : dict
            The dictionary that contains all objects.

        Returns
        -------
        object : dict
            The updated dictionary.
        """
        world = self.world
        tl_list = world.get_actors().filter('traffic.traffic_light*')

        objects.update({'traffic_lights': []})

        for tl in tl_list:
            distance = self.dist(tl)
            if distance < self.traffic_light_thresh:
                traffic_light = TrafficLight(tl.get_location(),tl.get_state())
                objects['traffic_lights'].append(traffic_light)
        return objects
    
    def destroy(self):
        """
        Destroy sensors.
        """
        if self.rgb_camera:
            for rgb_camera in self.rgb_camera:
                rgb_camera.sensor.destroy()
        
        if self.lidar:
            for lidar in self.lidar:
                lidar.sensor.destroy()

        if self.radar:
            for radar in self.radar:
                radar.sensor.destroy()
        
        if self.cam_vis_flag:
            cv2.destroyAllWindows()

        if self.lidar_vis_flag:
            for o3d_vis in self.o3d_vis:
                o3d_vis.destroy_window()

        if self.radar_vis_flag:
            for o3d_vis_radar in self.o3d_vis_radar:
                o3d_vis_radar.destroy_window()

if __name__ == "__main__":
    pass