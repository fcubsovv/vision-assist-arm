# state control class
import time
import math
from project.states import States
from project.target_object import TargetObject
from project.get_frame_function import get_annotated_frame
import cv2
from project.constants import Constants
from project.utils import convert_to_center_angles_coordinates
from project.image_class import Image
from .distance_sensor import get_distance
from project.motor_class import Motors


# constants
model = Constants.model
tolerance = Constants.tolerance
angle_tolerance = Constants.angle_tolerance  # in degrees
image_size = Constants.image_size

height = Image.height
width = Image.width

center_x = Image.center_x
center_y = Image.center_y

# test:
end_coords = [234, 2, 753]
last_angle = 2


class StateControl():
    def __init__(self, state=States.AIMING):
        self.state = state
        self.target_object = TargetObject()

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
        # Wait for button press
        pass

    def handle_listening(self):
        pass

    def handle_aiming(self):
        annotated_frame, results_0, boxes = get_annotated_frame()
        
        while self.state == States.AIMING:
           # print(height, width)
            annotated_frame, results_0, boxes= get_annotated_frame()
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
            #cv2.setUseOptimized(True)
            # logic starts
            if self.if_target_obj_detected(boxes):
                print("detected")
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
                # Add label, coordinates, distance for the test
                
            
                if self.target_object.on_cross:
                    print("on cross")  # test
                    self.target_object.measure_distance_to_object()
                    self.target_object.distance_to_object
                    print(self.target_object.distance_to_object)

                    # REDO WHAT TO DO WITH UNAVALIABLE_OBJECTS may occur an error if it's not enough fast !
                    if self.target_object.distance_to_object is None:
                        #
                        print("Unavaliable object, what to do with this???")

                    else:  # transition to stage MOVING
                        self.transition_to(States.MOVING)
                        #cv2.destroyAllWindows()

                else:
                    print("not on cross")
                    self.handle_aiming_with_target()
                    self.target_object.distance_to_object = None
            else:
                self.handle_aiming_wihtout_target(boxes)
                   

                # test
                label = f"{self.target_object.name} {self.target_object.on_cross} {self.target_object.distance_to_object}"
                cv2.putText(annotated_frame, label,
                            (int(x1), int(y1)-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                            (0, 255, 0), 2)
                
            cv2.imshow("Camera", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):  # Press 'q' to quit
                break
            

    def handle_MOVING(self):
        while self.state == States.MOVING:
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
            #check wether the object is on_cross, if not=> state aiming
            if not self.if_target_obj_detected(boxes):
                time.sleep(0.01)
                if not self.if_target_obj_detected(boxes):
                    self.transition_to(States.AIMING)
            else:
                self.identify_target_object_position(
                    boxes)
                if not self.target_object.on_cross:
                    time.sleep(0.01)
                    if not self.target_object.on_cross:
                        self.transition_to(States.AIMING)
                    
            cv2.imshow("Camera", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):  # Press 'q' to quit
                break
            

    def handle_gripping(self):
        pass

    def handle_delivering(self):
        pass

    def handle_error(self):
        pass

    def handle_aiming_wihtout_target(self, boxes):
        while not self.if_target_obj_detected(boxes):
            #esp.infinity_moving('0', 'po chasovoi')
            print("esp.infinity_moving('0', 'po chasovoi')")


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

    def identify_target_object_position(self, detections):
        boxes_array = detections.xyxy.cpu().numpy()
        confidences = detections.conf.cpu().numpy()
        class_ids = detections.cls.cpu().numpy().astype(int)

        detected_targets = []
        for box, conf, cls_id in zip(boxes_array, confidences, class_ids):
            if cls_id == self.target_object.class_id:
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
        self.target_object.center_coordinates = target['center_coordinates']
        self.target_object.angles_coordinates = target["angles_coordinates"]

    def handle_aiming_with_target(self):
        #calculate an angles to turn 
        delta_x = self.target_object.center_coordinates[0]
        tan_of_angle_to_turn_width = delta_x * 2 * math.tan(Image.width_fov_rad) / width
        angle_to_turn_width = math.degrees(math.atan(tan_of_angle_to_turn_width))
        
        delta_y = self.target_object.center_coordinates[1]
        tan_of_angle_to_turn_height = delta_y * 2 * math.tan(Image.height_fov_rad) / height
        angle_to_turn_height = math.degrees(math.atan(tan_of_angle_to_turn_height))
        
        print(angle_to_turn_width,angle_to_turn_height)
        #esp.turn_to_angle('0', angle_to_turn_width)
        #esp.turn_to_angle('3', angle_to_turn_height)
