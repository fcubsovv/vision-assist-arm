# gets several measurtements and finds out if more measurements nee
import math
from .constants import Constants

t = Constants.t
acceptable_error_percent = Constants.acceptable_error_percent



# gets array as an argument, returns None orthe distance
def LSM_what_is_the_distance(measurements=[]):
    number_of_measurements = len(measurements)
    if number_of_measurements == 0:
        print("The object is not avaliable, finding another")
        return None
    arithmetic_mean = sum(measurements)/number_of_measurements
    error = t*math.sqrt(sum((x - arithmetic_mean)**2 for x in measurements) /
                        (number_of_measurements*(number_of_measurements-1)))
    if error/arithmetic_mean > acceptable_error_percent:
        return None
    else:
        return arithmetic_mean

