import enum
from enum import auto
import cv2
import time
from picamera2 import Picamera2
from ultralytics import YOLO
from project.distance_sensor import get_distance
from project.unavaliable_object import UnavaliableObject
# unavaliable_obj(class UnavaliableObjects), unavaliable_objects_list [UnavaliableObject([])], tolerance, angle_tolerance
from project.is_there_same_object import is_there_same_object
import math
import numpy as np
# from target_object_class import TargetObject


def convert_to_center_angles_coordinates(x, y, width, height):
    # Convert from top-left origin to center origin angles_coordinates
    center_x = x - (width / 2)
    center_y = (height / 2) - y  # Note: y is inverted to make up positive
    return center_x, center_y

# model = YOLO("yolov10n.pt")
model = YOLO("yolov8n_ncnn_model")
name_to_id = {v: k for k, v in model.names.items()}


@enum.unique
class States(enum.IntEnum):  # states declaration
    IDLE = 0
    AIMING = auto()
    MOVING = auto()
    GRIPPING = auto()
    DELIVERING = auto()
    ERROR = auto()


tolerance = 40
angle_tolerance = 3  # in degrees
image_size = 160

cap = cv2.VideoCapture(0)
# test for if target object is unavaliable
test_coordinates = [23, 143, 54]


class TargetObject():
    def __init__(self, object_name="bottle", object_ordinate=None, object_abscissa=None, angles_coordinates=[], on_cross=False, distance=None, unavaliable_objects=[], absolute_coordinates=None):
        self.name = object_name
        self.class_id = name_to_id[object_name]
        self.angles_coordinates = angles_coordinates
        self.center_coordinates = [object_abscissa, object_ordinate]
        self.on_cross = on_cross
        self.distance_to_object = distance
        # list = [{'coordinates' =  [Rxy, ANGLExy,HEIGHTz]},]
        self.unavaliable_objects_list = unavaliable_objects
        self.absolute_coordinates = absolute_coordinates
    # methods

    def set_if_on_cross(self):  # set if in target area
        self.on_cross = (abs(self.center_coordinates[0]) <= tolerance) and (
            abs(self.center_coordinates[1]) <= tolerance)

    # if there is target object, if such=> get abscissa, ordinata, angles_coordinates: may occur an error if there are several with the same confidence
    def identify_target_object_position(self, detections):
        boxes_array = detections.xyxy.cpu().numpy()
        confidences = detections.conf.cpu().numpy()
        class_ids = detections.cls.cpu().numpy().astype(int)
        ret, frame = cap.read()
        # height, width = frame.shape[:2]
        height, width = frame.shape[:2]

        detected_targets = []
        for box, conf, cls_id in zip(boxes_array, confidences, class_ids):
            if cls_id == self.class_id:
                x1, y1, x2, y2 = box
                x_center = (x1 + x2)/2
                y_center = (y1 + y2)/2
                center_x, center_y = convert_to_center_angles_coordinates(
                    x_center, y_center, width, height)
                detected_targets.append({
                    'angles_coordinates': box,  # [x1,y1,x2,y2]
                    'confidence': conf,
                    'center_coordinates': [center_x, center_y]
                })
        target = max(detected_targets, key=lambda x: x["confidence"])
        self.center_coordinates = target['center_coordinates']
        self.angles_coordinates = target["angles_coordinates"]

    # redo
    # not accurate, write lsm to get more precise data
    def measure_the_distance(self):
        time.sleep(0.5)
        self.distance_to_object = get_distance()

    # end_coordinates = [Rxy, ANGLExy, HEIGHTz]
    def set_target_object_absolute_coordinates(self, end_coordinates, last_angle):
        self.absolute_coordinates = [(end_coordinates[0] + self.distance_to_object*math.cos(
            last_angle)), end_coordinates[1], end_coordinates[2] + self.distance_to_object*math.sin(last_angle)]


# test:
end_coords = [234, 2, 753]
last_angle = 2


class StateControl:
    def __init__(self):
        self.state = States.IDLE
        self.target_object = TargetObject()

    def execute_state(self):
        if self.state == States.IDLE:
            self.handle_idle()
        elif self.state == States.AIMING:
            self.handle_aiming()
        elif self.state == States.MOVING:
            self.handle_moving()
        elif self.state == States.GRIPPING:
            self.handle_gripping()
        elif self.state == States.DELIVERING:
            self.handle_delivering()
        elif self.state == States.ERROR:
            self.handle_error()

    def handle_idle(self):
        # Wait for button press
        pass

    def handle_aiming(self):
        while True:
            # Capture a frame from the camera
            #frame = picam2.capture_array()
            _, frame = cap.read()
            #frame_hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            kernel = np.ones((12,10), np.float32)/225
            
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            smoothed = cv2.filter2D(gray, -1, kernel)
            
            results = model(gray, imgsz=image_size)
            
            
            blur = cv2.GaussianBlur(gray,(15,15), 0)
            cv2.imshow('a',blur)
            # Create a clean copy for our custom annotations
            annotated_frame = gray.copy()

            height, width = annotated_frame.shape[:2]
            center_x, center_y = width//2, height//2
            cross_size = 20
            cross_thickness = 2
            cv2.line(annotated_frame,
                     (center_x - cross_size, center_y),
                     (center_x + cross_size, center_y),
                     (0, 0, 255), cross_thickness)

        # Vertical line
            cv2.line(annotated_frame,
                     (center_x, center_y - cross_size),
                     (center_x, center_y + cross_size),
                     (0, 0, 255), cross_thickness)

            # if detected objects with id of target object< identify the angles_coordinates of target object
            if self.if_target_obj_detected(results[0].boxes):
                self.target_object.identify_target_object_position(
                    results[0].boxes)

                # Only draw the target object, draw diagonals and the rectangle
                if hasattr(self.target_object, 'angles_coordinates'):
                    x1, y1, x2, y2 = self.target_object.angles_coordinates
                    cv2.rectangle(annotated_frame,
                                  (int(x1), int(y1)),
                                  (int(x2), int(y2)),
                                  (0, 255, 0), 2)  # Green rectangle
                    # Draw diagonals (in blue)
                    cv2.line(annotated_frame,
                             (int(x1), int(y1)),
                             (int(x2), int(y2)),
                             (255, 0, 0), 2)  # Top-left to bottom-right

                    cv2.line(annotated_frame,
                             (int(x1), int(y2)),
                             (int(x2), int(y1)),
                             (255, 0, 0), 2)  # Bottom-left to top-right
                    # Add label, coordinates, distance for the test
                    self.target_object.set_if_on_cross()
                    if self.target_object.on_cross:
                        print("on cross")  # test
                        self.target_object.measure_the_distance()
                        time.sleep(0.5)
                        if self.target_object.distance_to_object is None:  # REDO WHAT TO DO WITH UNAVALIABLE_OBJECTS
                            # unavaliable_obj = UnavaliableObject(
                            #     [test_coordinates])
                            # if is_there_same_object(unavaliable_obj, self.target_object.unavaliable_objects_list, tolerance, angle_tolerance):
                            #     self.target_object.unavaliable_objects_list.append(
                            #         unavaliable_obj)
                            # print(len(self.target_object.unavaliable_objects_list))
                            print("Unavaliable object, what to do with this???")

                        else:
                            self.target_object.set_target_object_absolute_coordinates(
                                end_coords, last_angle)
                            print(self.target_object.absolute_coordinates)
                            self.handle_moving()

                    else:
                        self.handle_aiming_with_target()
                        self.target_object.distance_to_object = None

                    # test
                    label = f"{self.target_object.name} {self.target_object.on_cross} {self.target_object.distance_to_object}"
                    cv2.putText(annotated_frame, label,
                                (int(x1), int(y1)-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                                (0, 255, 0), 2)

            # Show FPS
            inference_time = results[0].speed['inference']
            fps = 1000 / inference_time
            text = f'FPS: {fps:.1f}'
            font = cv2.FONT_HERSHEY_SIMPLEX
            text_size = cv2.getTextSize(text, font, 1, 2)[0]
            text_x = annotated_frame.shape[1] - text_size[0] - 10
            text_y = text_size[1] + 10
            cv2.putText(annotated_frame, text, (text_x, text_y),
                        font, 1, (255, 255, 255), 2, cv2.LINE_AA)

            cv2.imshow("Camera", annotated_frame)
            if cv2.waitKey(1) == ord("q"):
                break

        # Close all windows
        cv2.destroyAllWindows()

    def handle_moving(self):
        pass

    def handle_gripping(self):
        pass

    def handle_delivering(self):
        pass

    def handle_error(self):
        pass

    def handle_aiming_movement(self):
        pass
        # methods

    def set_target_object_name(self, name):
        self.target_object.name = name

    def transition_to(self, next_state):
        print(f"Transitioning from {self.state.name} to {next_state.name}")
        self.state = next_state

    # return if an object is even seen
    def if_target_obj_detected(self, detections):
        class_ids = detections.cls.cpu().numpy().astype(int)
        detected_classes = [model.names[class_id] for class_id in class_ids]
        if self.target_object.name in detected_classes:
            return True
        else:
            return False

    def handle_aiming_with_target(self):
        pass


# Create controller instance
controller = StateControl()
# controller.set_target_object_name("bottle")
controller.handle_aiming()
