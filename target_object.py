# target_object class
import math
from project.constants import Constants
from project.utils import name_to_id
from .distance_sensor import get_distance
model = Constants.model
tolerance = Constants.tolerance


class TargetObject():
    def __init__(self, object_name="bottle", object_ordinate=None, object_abscissa=None, angles_coordinates=[], absolute_coordinates=None, distance=None):  # need inner class States
        self.name = object_name
        self.class_id = name_to_id[object_name]
        self.angles_coordinates = angles_coordinates#basically its edges coordinates
        self.center_coordinates = [object_abscissa, object_ordinate]
        self.absolute_coordinates = absolute_coordinates
        self.distance_to_object = distance
    # methods
       
    def measure_distance_to_object(self):
        self.distance_to_object = get_distance()
        

    def set_target_object_absolute_coordinates(self, end_coordinates, last_angle):
        if self.distance_to_object == None:
            self.absolute_coordinates = None
        self.absolute_coordinates = [(end_coordinates[0] + self.distance_to_object*math.cos(
            last_angle)), end_coordinates[1], end_coordinates[2] + self.distance_to_object*math.sin(last_angle)]

    @property
    def on_cross(self):
        if self.center_coordinates is None or None in self.center_coordinates:
            return False
        return (abs(self.center_coordinates[0]) <= tolerance) and (abs(self.center_coordinates[1]) <= tolerance)
