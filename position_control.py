# class for controlling position
from project.constants import Constants
from project.ESP import ESP
import numpy as np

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
        self.shoulder_angle_deg = esp.get_motor_angle(1)  # is redundant or not
        self.last_point_absolute_coordinates = calculating_last_point()

    def move_to_aiming_position(self):
        self.find_position()
        shoulder_to_turn = Constants.Position.shoulder_aiming_angle - self.shoulder_angle_deg
        esp.rotate_motor('1', shoulder_to_turn, Constants.APS.move_to_pos)
        elbow_to_turn = Constants.Position.elbow_aiming_angle - self.elbow_angle_deg
        esp.rotate_motor('2', elbow_to_turn, Constants.APS.move_to_pos)
        print("moving to aiming position")
        timer = max(shoulder_to_turn,elbow_to_turn)/Constants.APS.move_to_pos
        return timer
       

    def move_to_zero_position(self):
        self.find_position()
        esp.rotate_motor('1', -self.shoulder_angle_deg, Constants.APS.move_to_pos)
        esp.rotate_motor('2', -self.elbow_angle_deg, Constants.APS.move_to_pos)

# get angles from real motors
theta_0 = esp.get_motor_angle(0)
theta_1 = esp.get_motor_angle(1)
theta_2 = esp.get_motor_angle(2)


length_1, length_2 = Constants.Proportions.length_d1, Constants.Proportions.length_d2

base_height = Constants.Proportions.base_height
# vector = [Rxy, HEIGHTz]
def calculating_last_point():
    D1 = np.array([length_1*np.cos(np.radians(theta_1)),
                  length_1*np.sin(np.radians(theta_1))])

    D2 = np.array([length_2*np.cos(np.radians(theta_1+theta_2)),
                   length_2*np.sin(np.radians(theta_1+theta_2))])

    X = D1+D2

    coordinates = X.tolist()

    coordinates.insert(1, theta_0)
    coordinates[2] += base_height

    return coordinates  # list = [Rxy, ANGLEdeg, HEIGHTz]
