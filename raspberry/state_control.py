# state control class
import time
import RPi.GPIO as GPIO
import math
from project.states import States
from project.stop_event import stop
from project.target_object import TargetObject, UnavaliableObject
from project.get_frame_function import get_annotated_frame
import cv2
from project.constants import Constants
from project.utils import convert_to_center_angles_coordinates, check_if_object_is_withing_the_region_of_space, is_there_same_object, to_turn_horisontally, to_turn_vertically, filter_unavaliable_object_list, calculate_an_angles_to_turn
from project.image_class import Image
from .position_control import esp

from .position_control import calculating_last_point


GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(Constants.PINS.GPIO_INPUT_IDLE_BUTTON,
           GPIO.IN, pull_up_down=GPIO.PUD_DOWN)


# constants
model = Constants.model
tolerance = Constants.tolerance
angle_tolerance = Constants.angle_tolerance  # in degrees
image_size = Constants.image_size

# image
height = Image.height
width = Image.width
center_x = Image.center_x
center_y = Image.center_y


class StateControl():
    def __init__(self, robot, state=States.IDLE, angle=None, prev=None):
        self.robot = robot
        self.state = state
        self.prev_state = prev
        self.target_object = TargetObject()
        self.unavaliable_objects_list = []
        self.angle_of_last_detected_object = angle

    def execute_state(self):
        if self.state == States.IDLE:
            self.handle_idle()
        elif self.state == States.AIMING:
            self.handle_aiming()
        elif self.state == States.MOVING:
            self.handle_MOVING()
        elif self.state == States.GRIPPING:
            self.handle_gripping()
        elif self.state == States.DELIVERING:
            self.handle_delivering()
        elif self.state == States.ERROR:
            self.handle_error()

    def handle_idle(self):
        while self.state == States.IDLE and not stop.is_set():
            time.sleep(1)
            print("IDLE")
            if GPIO.input(Constants.PINS.GPIO_INPUT_IDLE_BUTTON) == GPIO.HIGH:
                self.transition_to(States.AIMING)

    def handle_listening(self):
        while self.state == States.LISTENING and not stop.is_set():
            pass

    def handle_aiming(self):
        if self.prev_state == States.IDLE:
            annotated_frame, results_0, boxes = get_annotated_frame()
            timer = self.robot.position_control.move_to_aiming_position()
            if timer>1:
                time.sleep(timer-0.8)
            if not self.if_target_obj_detected(boxes):
                self.handle_aiming_wihtout_target(boxes)
            
        while self.state == States.AIMING and not stop.is_set():
           # print(height, width)
            annotated_frame, results_0, boxes = get_annotated_frame()
            # if detected objects with id of target object< identify the angles_coordinates of target object
            # useless close in the centre
            cross_size = 20
            cross_thickness = 2
            cv2.line(annotated_frame,
                     (center_x - cross_size, center_y),
                     (center_x + cross_size, center_y),
                     (0, 0, 255), cross_thickness)
            cv2.line(annotated_frame,
                     (center_x, center_y - cross_size),
                     (center_x, center_y + cross_size),
                     (0, 0, 255), cross_thickness)
            # Show FPS
            inference_time = results_0.speed['inference']
            fps = 1000 / inference_time
            text = f'FPS: {fps:.1f}'
            font = cv2.FONT_HERSHEY_SIMPLEX
            text_size = cv2.getTextSize(text, font, 1, 2)[0]
            text_x = annotated_frame.shape[1] - text_size[0] - 10
            text_y = text_size[1] + 10
            cv2.putText(annotated_frame, text, (text_x, text_y),
                        font, 1, (255, 255, 255), 2, cv2.LINE_AA)
            # cv2.setUseOptimized(True)
            # logic starts
            
            if self.if_target_obj_detected(boxes):
                print("detected")
                esp.stop('0')
                self.identify_target_object_position(
                    boxes)
                print("get")

                # Only draw the target object, draw diagonals and the rectangle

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

                if self.target_object.on_cross:
                    print("on cross")  # test
                    self.transition_to(States.MOVING)
                    

                else:
                    print("not on cross")
                    self.handle_aiming_with_target()
                    #self.target_object.distance_to_object = None

            cv2.imshow("Camera", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):  # Press 'q' to quit
                break

    def handle_MOVING(self):
        while self.state == States.MOVING and not stop.is_set():
            print('moving')
            annotated_frame, results_0, boxes = get_annotated_frame()
            # Show FPS for test
            inference_time = results_0.speed['inference']
            fps = 1000 / inference_time
            text = f'FPS: {fps:.1f}'
            font = cv2.FONT_HERSHEY_SIMPLEX
            text_size = cv2.getTextSize(text, font, 1, 2)[0]
            text_x = annotated_frame.shape[1] - text_size[0] - 10
            text_y = text_size[1] + 10
            cv2.putText(annotated_frame, text, (text_x, text_y),
                        font, 1, (255, 255, 255), 2, cv2.LINE_AA)

            # check wether the object is on_cross, if not=> state aiming
            if not self.if_target_obj_detected(boxes):
                time.sleep(0.01)
                if not self.if_target_obj_detected(boxes):
                    self.transition_to(States.AIMING)
            else:
                print('identify')
                self.identify_target_object_position(
                    boxes)
                print(self.target_object.on_cross)
                if not self.target_object.on_cross:
                    time.sleep(0.01)
                    if not self.target_object.on_cross:
                        self.transition_to(States.AIMING)

            self.target_object.measure_distance_to_object()
            print('measuring')
            print(self.target_object.distance_to_object)
            time.sleep(0.01)
            # REDO WHAT TO DO WITH UNAVALIABLE_OBJECTS may occur an error if it's not enough fast !
            if self.target_object.distance_to_object is None:
                # when nothing detected tha
                self.add_to_unavaliable_list()
                self.transition_to(States.AIMING)
                print("Unavaliable object, added to unavaliable object list")

            self.target_object.calculate_absolute_coordinates()
            print('coords calculated')

            # check is such polugon even exists
            if not check_if_object_is_withing_the_region_of_space(self.target_object.absolute_coordinates):
                self.add_to_unavaliable_list()
                self.transition_to(States.AIMING)
                print("Unavaliable object, added to unavaliable object list")

            shoulder_angle_to_turn, elbow_angle_to_turn = calculate_an_angles_to_turn(self.target_object.absolute_coordinates,esp.get_motor_angle(1)+ esp.get_motor_angle(2))
            if shoulder_angle_to_turn is None and elbow_angle_to_turn is None:
                self.handle_error('angles are none! line 184 state_control')
            else:
                esp.rotate_motor('1', shoulder_angle_to_turn, 5)
                esp.rotate_motor('2', elbow_angle_to_turn,
                                 5)  # dvigaetsia da tseli
            self.target_object.calculate_absolute_coordinates()
            constnt = esp.get_motor_angle(1) + esp.get_motor_angle(2)
            last_point = calculating_last_point()
            Clause = abs(last_point[0] - self.target_object.absolute_coordinates[0]) <= Constants.tolerance and abs(self.target_obejct.absolute_coordinates[2] -
                                                                                                                    last_point[2]) <= Constants.tolerance and abs(self.target_object.absolute_cordinates[1] - last_point[1]) <= Constants.angle_tolerance
            if Clause:
                self.transition_to(States.DELIVERING)  # next state
            cv2.imshow("Camera", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):  # Press 'q' to quit
                break

    def handle_gripping(self):
        pass

    def handle_delivering(self):
        self.robot.position_control.move_to_zero_position()

    # if an eror occured => print what error is this
    def handle_error(self, error_label: str = 'unlabeled error'):
        print(f'error occured: {error_label}')

    def handle_aiming_wihtout_target(self, boxes):
        direction = False
        if self.angle_of_last_detected_object is not None:
            if (esp.get_motor_angle(0) - self.angle_of_last_detected_object) >= 0:
                direction = True
        if not self.if_target_obj_detected(boxes):
            esp.infinity_moving('0', Constants.APS.seeking, direction)
        if self.if_target_obj_detected(boxes) or stop.is_set():
            esp.stop('0')

    def set_target_object_name(self, name):
        self.target_object.name = name

    def transition_to(self, next_state):
        print(f"Transitioning from {self.state.name} to {next_state.name}")
        self.prev_state = self.state
        self.state = next_state
        

    # return if an object is even seen redundant
    def if_target_obj_detected(self, detections):
        class_ids = detections.cls.cpu().numpy().astype(int)
        detected_classes = [model.names[class_id] for class_id in class_ids]
        if self.target_object.name in detected_classes:
            return True
        
        else:
            return False

    def identify_target_object_position(self, detections):
        boxes_array = detections.xyxy.cpu().numpy()
        confidences = detections.conf.cpu().numpy()
        class_ids = detections.cls.cpu().numpy().astype(int)
        # and a list of unavaliable objects class of UnavalibleObject

        detected_targets = []
        for box, conf, cls_id in zip(boxes_array, confidences, class_ids):
            if (cls_id == self.target_object.class_id):
                x1, y1, x2, y2 = box
                x_center = (x1 + x2)/2
                y_center = (y1 + y2)/2
                center_x, center_y = convert_to_center_angles_coordinates(
                    x_center, y_center, width, height)
                un_obj_tested = UnavaliableObject(
                    cls_id, esp.get_motor_angle(0) + to_turn_horisontally(center_x))
                if not (is_there_same_object(un_obj_tested, self.unavaliable_objects_list)):
                    self.angle_of_last_detected_object = un_obj_tested.angle_deg
                    detected_targets.append({
                        'angles_coordinates': box,  # [x1,y1,x2,y2]
                        'confidence': conf,
                        'center_coordinates': [center_x, center_y]
                    })
        target = max(detected_targets, key=lambda x: x["confidence"])
        self.target_object.center_coordinates = target['center_coordinates']
        self.target_object.angles_coordinates = target["angles_coordinates"]

    def handle_aiming_with_target(self):
        # calculate an angles to turn
        delta_x = self.target_object.center_coordinates[0]
        angle_to_turn_width = to_turn_horisontally(delta_x)

        delta_y = self.target_object.center_coordinates[1]
        angle_to_turn_height = to_turn_vertically(delta_y)

        print(angle_to_turn_width, angle_to_turn_height)

        esp.rotate_motor('0', angle_to_turn_width, 3)
        esp.rotate_motor('2', angle_to_turn_height, 3)

    def add_to_unavaliable_list(self):
        unavaliable_object = UnavaliableObject(
            self.target_object.class_id, esp.get_motor_angle(0))
        # if there arent such objects in unavaliable list, add anobject here
        if not is_there_same_object(unavaliable_object, self.unavaliable_objects_list):
            self.unavaliable_objects_list.append(
                unavaliable_object)
            self.unavaliable_objects_list = filter_unavaliable_object_list(  # deletes form list everything expired
                esp.get_motor_angle(0), self.unavaliable_objects_list)
