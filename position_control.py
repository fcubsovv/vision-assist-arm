# class for controlling position
from project.constants import Constants
from project.state_control import esp  # move to robot file?
from project.calculating_last_point import calculating_last_point
from project.ESP import ESP
from project.constants import Constants

esp = ESP('/dev/ttyS0', 115200)


class PositionControl():
    def __init__(self, lpac=None, elan=None, shan=None):
        # self.wrist_angle_deg = last_angle
        self.elbow_angle_deg = elan
        self.shoulde_angle_deg = shan
        self.last_point_absolute_coordinates = lpac

    # methods
    def find_position(self):
       # self.wrist_angle_deg = esp.get_angle('1') + esp.get_angle('2') + esp.get_angle('3')
        self.elbow_angle_deg = esp.get_motor_angle(1) + esp.get_motor_angle(2)
        self.shoulder_angle_deg = esp.get_angle(1)  # is redundant or not
        self.last_point_absolute_coordinates = calculating_last_point

    def move_to_aiming_position(self):
        self.find_position()
        shoulder_to_turn = Constants.Position.shoulder_aiming_angle - self.shoulder_angle_deg
        esp.rotate_motor('1', shoulder_to_turn, 15)
        elbow_to_turn = Constants.Position.elbow_aiming_angle - self.elbow_angle_deg
        esp.rotate_motor('2', elbow_to_turn, 15)
        print("moving to aiming position")

    def move_to_zero_position(self):
        self.find_position()
        esp.rotate_motor('1', -self.shoulder_angle_deg, 15)
        esp.rotate_motor('2', -self.elbow_angle_deg, 15)
