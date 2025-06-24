import numpy as np
from project.constants import Constants

# get angles from real motors
# theta_0 = esp.get_angle('0')
# theta_1 = esp.get_angle('1')
# theta_2 = esp.get_angle('2')
# theta_3 = esp.get_angle('3')
# test
theta_0 = 0.6
theta_1 = 1  # in degrees
theta_2 = 0.3
theta_3 = 0.8

length_1, length_2, length_3 = Constants.Proportions.length_d1, Constants.Proportions.length_d2, Constants.Proportions.length_d3

base_height = Constants.Proportions.base_height
# vector = [Rxy, HEIGHTz]
def calculating_last_point():
    D1 = np.array([length_1*np.cos(np.radians(theta_1)),
                  length_1*np.sin(np.radians(theta_1))])

    D2 = np.array([length_2*np.cos(np.radians(theta_1+theta_2)),
                   length_2*np.sin(np.radians(theta_1+theta_2))])

    D3 = np.array([length_3*np.cos(np.radians(theta_1+theta_2+theta_3)),
                   length_3*np.sin(np.radians(theta_1+theta_2+theta_3))])

    X = D1+D2+D3

    coordinates = X.tolist()

    coordinates.insert(1, theta_0)
    coordinates[2] += base_height

    return coordinates  # list = [Rxy, ANGLEdeg, HEIGHTz]
