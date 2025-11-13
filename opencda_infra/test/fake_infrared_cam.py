# -*- coding: utf-8 -*-
"""
Code description.
"""
# Author: Zhaoliang Zheng <zhz03@g.ucla.edu>
# License: TDG-Attribution-NonCommercial-NoDistrib

import carla
import numpy as np

# Connect to the CARLA server
client = carla.Client('localhost', 2000)
client.set_timeout(10.0)
world = client.get_world()

# Create a camera blueprint
blueprint_library = world.get_blueprint_library()
camera_bp = blueprint_library.find('sensor.camera.rgb')

# Set camera parameters
camera_bp.set_attribute('image_size_x', '800')
camera_bp.set_attribute('image_size_y', '600')
camera_bp.set_attribute('fov', '90')

# Attach the camera to a vehicle
transform = carla.Transform(carla.Location(x=0.8, z=1.7))
vehicle = world.spawn_actor(carla.ActorBlueprint('vehicle.audi.a2'), carla.Transform())
camera = world.spawn_actor(camera_bp, transform, attach_to=vehicle)

# Listen to camera data
def process_image(image):
    array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
    array = np.reshape(array, (image.height, image.width, 4))  # RGBA format
    array = array[:, :, :3]  # Get RGB
    return array

camera.listen(lambda image: process_image(image))

# 2 Conversion from RGB to Infrared images
# Converting RGB images to infrared-style images can mimic the specific wavelength of light captured by an infrared camera.
# This usually involves adjusting the color channels and brightness of the image. A simple approach is to enhance the red channel of the image
# and reduce the intensity of the blue and green channels.

def rgb_to_infrared(rgb_array):
    # Assume infrared images are mainly determined by the red channel data, and adjust brightness and contrast
    infrared_image = rgb_array[:, :, 0]  # Get the red channel
    infrared_image = np.stack([infrared_image]*3, axis=-1)  # Copy to three channels
    infrared_image = infrared_image * 0.299 + rgb_array * 0.701  # Enhance the red channel
    return infrared_image.astype(np.uint8)

# Use this conversion function in the camera.listen callback
camera.listen(lambda image: rgb_to_infrared(process_image(image)))


# 3 Viewing and validating results
import matplotlib.pyplot as plt

def show_image(image):
    plt.imshow(image)
    plt.show()

camera.listen(lambda image: show_image(rgb_to_infrared(process_image(image))))



# -----------------------------------
import carla
import numpy as np
import matplotlib.pyplot as plt

# Set up and retrieve data from depth and semantic segmentation cameras
def setup_camera(world, vehicle, camera_type, attributes):
    camera_bp = world.get_blueprint_library().find(camera_type)
    for attr_name, attr_value in attributes.items():
        camera_bp.set_attribute(attr_name, attr_value)
    camera = world.spawn_actor(camera_bp, carla.Transform(carla.Location(x=1.5, z=2.4)), attach_to=vehicle)
    return camera

def process_depth(image):
    # Convert depth image to grayscale
    image.convert(carla.ColorConverter.Depth)
    array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
    array = np.reshape(array, (image.height, image.width, 4))
    array = array[:, :, :3]
    return array[:,:,0]  # Get single channel as all channels are the same

def process_semantic(image):
    # Convert semantic segmentation image to differentiate different objects with different colors
    image.convert(carla.ColorConverter.CityScapesPalette)
    array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
    array = np.reshape(array, (image.height, image.width, 4))
    return array[:, :, :3]

def combine_depth_semantic(depth, semantic):
    # Synthesize infrared images based on depth and semantic information
    infrared = np.copy(semantic)  # Use semantic image as base
    infrared[:,:,0] += depth * 0.5  # Enhance red channel to mimic temperature effect
    infrared = np.clip(infrared, 0, 255)  # Limit maximum value to avoid overflow
    return infrared.astype(np.uint8)

# Main function or experimental setup
client = carla.Client('localhost', 2000)
world = client.get_world()
vehicle = world.spawn_actor(carla.ActorBlueprint('vehicle.audi.a2'), carla.Transform())

# Set up cameras
depth_camera = setup_camera(world, vehicle, 'sensor.camera.depth', {'image_size_x': '800', 'image_size_y': '600', 'fov': '90'})
semantic_camera = setup_camera(world, vehicle, 'sensor.camera.semantic_segmentation', {'image_size_x': '800', 'image_size_y': '600', 'fov': '90'})

# Listen and process image data
depth_camera.listen(lambda image: process_depth(image))
semantic_camera.listen(lambda image: process_semantic(image))

# Simplified example, should refine the logic of combining and displaying listener data
# For example, events, locks, and other synchronization mechanisms can be used to ensure synchronized processing and display of data

if __name__ == "__main__":
    pass

