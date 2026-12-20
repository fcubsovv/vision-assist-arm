from ultralytics import YOLO


class Constants:
    model = YOLO("yolov8n_ncnn_model")
    tolerance = 15
    angle_tolerance = 3  # in degrees
    image_size = 160
    t = 2.5  # Student's coefficient
    acceptable_error_percent = 0.15
    maximum_distance_millimetres = 2000  # default 150sm; change the range if needed
    sonic_speed_millimetres = 343200
    num_of_measurements = 30  # default is 10,  it's reasonable to do 25 and more
    # distance is great or targ_object is smal => Nones; how maby None's could the measurements[] contain
    acceptable_num_of_None = 4

    class Proportions:
        length_d1 = 76
        length_d2 = 34
        #length_d3 = 43
        base_height = 2

    class PINS:
        GPIO_INPUT_EXCEPTION_BUTTON = 25
        GPIO_INPUT_IDLE_BUTTON = 17
        GPIO_TRIG_ULTRASONIC = 23
        GPIO_ECHO_ULTRASONIC = 24

    class Position:
        shoulder_aiming_angle = 135
        elbow_aiming_angle = 25
        
    class APS:
        move_to_pos = 15
        aiming = 5
        seeking = 5
