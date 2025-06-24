from project.constants import Constants
import math
model = Constants.model
import cv2


def set_target_object_absolute_coordinates(self, end_coordinates, last_angle):
    self.absolute_coordinates = [(end_coordinates[0] + self.distance_to_object*math.cos(
        last_angle)), end_coordinates[1], end_coordinates[2] + self.distance_to_object*math.sin(last_angle)]


def convert_to_center_angles_coordinates(x, y, width, height):
    center_x = x - (width / 2)
    center_y = (height / 2) - y
    return center_x, center_y

    
name_to_id = {v: k for k, v in model.names.items()}
