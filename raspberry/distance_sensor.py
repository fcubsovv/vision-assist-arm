# ultrasonic sensor code// returns distance in mm
from project.LSM_analyse import LSM_what_is_the_distance
import RPi.GPIO as GPIO
import time
from .constants import Constants
GPIO.setmode(GPIO.BCM)

GPIO_TRIG = Constants.PINS.GPIO_TRIG_ULTRASONIC
GPIO_ECHO = Constants.PINS.GPIO_ECHO_ULTRASONIC

GPIO.setup(GPIO_TRIG, GPIO.OUT)
GPIO.setup(GPIO_ECHO, GPIO.IN)

# constants
maximum_distance_millimetres = Constants. maximum_distance_millimetres # default 150sm; change the range if needed
sonic_speed_millimetres = Constants.sonic_speed_millimetres
num_of_measurements = Constants.num_of_measurements  # default is 30,  it's reasonable to do 25 and more
# distance is great or targ_object is smal => Nones; how maby None's could the measurements[] contain
acceptable_num_of_None = Constants.acceptable_num_of_None


def get_distance_single():
    # impulse
    GPIO.output(GPIO_TRIG, True)
    time.sleep(0.00001)
    GPIO.output(GPIO_TRIG, False)

    StartTime = time.time()
    StopTime = time.time()
    TimeOut = round((maximum_distance_millimetres*2) /
                    sonic_speed_millimetres, 5)
    distance = None

    while GPIO.input(GPIO_ECHO) == 0:
        StartTime = time.time()
        if time.time() - StartTime >= TimeOut:
            return None

    while GPIO.input(GPIO_ECHO) == 1:
        StopTime = time.time()
        if time.time() - StartTime >= TimeOut:
            return None

    DeltaT = StopTime - StartTime

    distance = round(DeltaT*sonic_speed_millimetres/2, 3)

    return distance


def cleanup():
    GPIO.cleanup()


def get_measurements_list():
    measurements = []
    for i in range(0, num_of_measurements):
        measurement = get_distance_single()
        if measurement is not None:
            measurements.append(measurement)
        time.sleep(0.0001)
    if len(measurements) < num_of_measurements - acceptable_num_of_None:
        measurements = []
    return measurements


def get_distance():#empty list or smth okay
    measurements = get_measurements_list()
    return LSM_what_is_the_distance(measurements)

