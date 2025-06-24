#class for controlling position
from project.constants import Constants
from project.state_control import esp#move to robot file?
from project.calculating_last_point import calculating_last_point

class PositionControl():
    def __init__(self, last_angle = None, lpac=None, elan = None, shan = None):
        wrist_angle_deg = last_angle
        elbow_angle_deg = elan
        shoulde_angle_deg = shan
        last_point_absolute_coordinates = lpac
        
    #methods
    def find_position(self):
        self.wrist_angle_deg = esp.get_angle('1') + esp.get_angle('2') + esp.get_angle('3')
        self.elbow_angle_deg = esp.get_angle('1') + esp.get_angle('2')
        self.shoulder_angle_deg = esp.get_angle('1')#is redundant or not
        self.last_point_absolute_coordinates = calculating_last_point
        
    def move_to_aiming_position(self):
        print("moving to aiming position")
        