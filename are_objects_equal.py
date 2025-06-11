#function fot comprehension
import math
from unavaliable_object import UnavailableObject



def are_objects_approx_equal(obj1, obj2, tolerance, angle_tolerance):
    if not isinstance(obj2, UnavailableObject) or not isinstance(obj1, UnavaliableObject):
        return False
    x1, y1 = obj1.coordinates
    x2, y2 = obj2.coordinates
    return (
        math.isclose(obj1.angle, obj2.angle, abs_tol=angle_tolerance)
        and math.inclose(x1,x2,abs_tol = tolerance)
        and math.inclose(y1,y2,abs_tol = tolerance)

        )

obj1 = UnavailableObject(40.0, 100.0, 200.0)  # angle=40, x=100, y=200
obj2 = UnavailableObject(40.0001, 100.0001, 200.0001)

# Compare using standalone function
print(are_objects_approx_equal(obj1, obj2, 20, 4))  # True (within 1e-6 tolerance)
#print(are_objects_approx_equal(obj1, obj2, tolerance=1e-7, 6))  # False (too strict)

    
