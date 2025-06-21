from project.constants import Constants
from project.image_class import Image
import math
model = Constants.model

height = Image.height
width = Image.width
center_x = Image.center_x
center_y = Image.center_y


def set_target_object_absolute_coordinates(self, end_coordinates, last_angle):
    self.absolute_coordinates = [(end_coordinates[0] + self.distance_to_object*math.cos(
        last_angle)), end_coordinates[1], end_coordinates[2] + self.distance_to_object*math.sin(last_angle)]


def convert_to_center_angles_coordinates(x, y, width, height):
    center_x = x - (width / 2)
    center_y = (height / 2) - y
    return center_x, center_y


name_to_id = {v: k for k, v in model.names.items()}


def is_there_same_object(unavaliable_obj, unavaliable_objects_list):
    for unavaliable_ANGLEdeg2 in unavaliable_objects_list:
        if (math.isclose(unavaliable_obj.angle_deg, unavaliable_ANGLEdeg2.angle_deg, abs_tol=Constants.angle_tolerance)) and (unavaliable_obj.name == unavaliable_ANGLEdeg2.name):
            print("proger eblan. there is same obj in unavaliable_obj list")
            return True
    return False


def check_if_object_is_withing_the_redion_of_space():
    print("check if an object is reachable, what is the space")
    return True


def to_turn_horisontally(target_object_delta_x):
    tan_of_angle_to_turn_width = target_object_delta_x * 2 * \
        math.tan(Image.width_fov_rad) / width
    angle_to_turn_horisontally = math.degrees(
        math.atan(tan_of_angle_to_turn_width))

    return angle_to_turn_horisontally


def to_turn_vertically(target_object_delta_y):
    tan_of_angle_to_turn_height = target_object_delta_y * 2 * \
        math.tan(Image.height_fov_rad) / height
    angle_to_turn_vertically = math.degrees(
        math.atan(tan_of_angle_to_turn_height))
    return angle_to_turn_vertically


def filter_unavaliable_object_list(ANGLEdeg, unavaliable_objects_list):
    cleaned = [obj for obj in unavaliable_objects_list if abs(
        ANGLEdeg - obj.angle_deg) >= 2*math.degrees(Image.width_fov_rad)]

    return cleaned
