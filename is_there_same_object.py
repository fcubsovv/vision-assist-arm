# function fot comprehension
import math
from project.unavaliable_object import UnavaliableObject

# compare two objjects, if values of those objects are approximately the same x

# absolute_coordinates = [Rxy, ANGLExy,HEIGHTz]

# unavaliable_objects_arr = [UnavailableObject(
#     [234, 90, 294]), UnavailableObject([23, 45, 876])]


def are_objects_approx_equal(obj1, obj2, tolerance, angle_tolerance):
    if not isinstance(obj2, UnavailableObject) or not isinstance(obj1, UnavailableObject):
        return False
    Rxy1, ANGLExy1, HEIGHTz1 = obj1.absolute_coordinates
    Rxy2, ANGLExy2, HEIGHTz2 = obj2.absolute_coordinates
    return (
        math.isclose(Rxy1, Rxy2, abs_tol=tolerance)
        and math.isclose(ANGLExy1, ANGLExy2, abs_tol=angle_tolerance)
        and math.isclose(HEIGHTz1, HEIGHTz2, abs_tol=tolerance)
    )


def is_there_same_object(unavaliable_object, unavaliable_objects_list, tolerance, angle_tolerance):
    for obj in unavaliable_objects_list:
        if (are_objects_approx_equal(unavaliable_object, obj, tolerance, angle_tolerance)):
            return True
    return False
