import enum
from enum import auto
import cv2
from picamera2 import Picamera2
from ultralytics import YOLO

# Set up the camera with Picam
picam2 = Picamera2()
picam2.preview_configuration.main.size = (1280, 1280)
picam2.preview_configuration.main.format = "BGR888"
picam2.preview_configuration.align()
picam2.configure("preview")
picam2.start()

# Load YOLOv8
model = YOLO("yolov8s-world.pt")
# for bettrer work using the nncn model
# model = YOLO("yolov8n_ncnn_model")


@enum.unique
class States(enum.IntEnum):  # states declaration
    IDLE = 0
    LISTENING = auto()
    AIMING = auto()
    MOVING = auto()
    GRIPPING = auto()
    DELIVERING = auto()
    ERROR = auto()


class TargetObject():
    def __init__(self, object_name="glasses", object_ordinate=None, object_abscissa=None, coordinates=[], on_the_cross=false):
        self.name = object_name
        self.ordinate = object_ordinate
        self.abscissa = object_abscissa
        self.coordinates = coordinates
        self.on_the_cross = on_the_cross

    def change_ordinate(self, speed=1):
        self.ordinate += speed

    def change_abscissa(self, speed=1):
        self.abscissa += speed


class DetectedObject():
    def __init__(self, ordinate, abscissa, confidence, name):
        self.ordinate = ordinate
        self.abscissa = abscissa
        self.confidence = confidence
        self.name = name


class StateControl:
    def __init__(self):
        self.state = States.IDLE
        self.target_object = TargetObject()
        self.image_size = 160

    def execute_state(self):
        if self.state == States.IDLE:
            self.handle_idle()
        elif self.state == States.LISTENING:
            self.handle_listening()
        elif self.state == States.DETECTING:
            self.handle_detecting()
        elif self.state == States.ADJUSTMENT:
            self.handle_adjustment()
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

    def handle_listening(self):
        # using google voice to text
        pass

    def handle_aiming(self):
        model.set_classes([self.target_object.name])
        while True:
            # Capture a frame from the camera
            frame = picam2.capture_array()
            frame_rgb = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB)  # from bgr to rgb

            # Run YOLO model on the captured frame and store the results
            results = model(frame_rgb, imgsz=320)
            center_x, center_y = self.image_size, self.image_size
            # Output the visual detection data
            annotated_frame = results[0].plot()

            # Get inference time
            inference_time = results[0].speed['inference']
            fps = 1000 / inference_time  # Convert to milliseconds
            text = f'FPS: {fps:.1f}'

            detected_objects = results[0].boxes.cls.tolist()
            # self.identify_target_object(results[0].boxes)
            self.identify_target_object(results[0].boxes)

            if self.target_object:
                # Draw the best object with special marking
                annotated_frame = results[0].plot()
                x1, y1, x2, y2 = self.target_object.coordinates
                cv2.rectangle(annotated_frame, (int(x1), int(y1)),
                              (int(x2), int(y2)), (0, 255, 0), 3)
                cv2.putText(annotated_frame, "Selected", (int(x1), int(y1)-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

            else:
                annotated_frame = results[0].plot()

            cv2.circle(annotated_frame, (center_x, center_y),
                       5, (0, 0, 255), -1)
            cv2.line(annotated_frame, (center_x-10, center_y),
                     (center_x+10, center_y), (0, 0, 255), 1)
            cv2.line(annotated_frame, (center_x, center_y-10),
                     (center_x, center_y+10), (0, 0, 255), 1)
            # Define font and position
            font = cv2.FONT_HERSHEY_SIMPLEX
            text_size = cv2.getTextSize(text, font, 1, 2)[0]
            # 10 pixels from the right
            text_x = annotated_frame.shape[1] - text_size[0] - 10
            text_y = text_size[1] + 10  # 10 pixels from the top

            # Draw the text on the annotated frame
            cv2.putText(annotated_frame, text, (text_x, text_y),
                        font, 1, (255, 255, 255), 2, cv2.LINE_AA)

            # Display the resulting frame
            cv2.imshow("Camera", annotated_frame)

            # Exit the program if q is pressed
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
        # methods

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

    def identify_target_object(self, detections):  # redo
        if len(detections) > 0:
            # Find the maximum confidence value
            max_confidence = detections.conf.max().item()
            center_x, center_y = self.image_size, self.image_size

            # Get all detections with this maximum confidence
            max_conf_detections = [
                det for det in detections if det.conf[0].item() == max_confidence]

            # If only one detection with max confidence
            if len(max_conf_detections) == 1:
                detection = max_conf_detections[0]
                x1, y1, x2, y2 = detection.xyxy[0].tolist()
                self.target_object.ordinate = (y1+y2)/2
                self.target_object.abscissa = (x1+x2)/2
                self.target_object.name = model.names[int(  # comment this for yolo nncn
                    detection.cls[0].item())]
                self.target_object.coordinates = [x1, y1, x2, y2]
            # If multiple detections with same max confidence
            else:
                # Find the one with minimum distance to center
                closest_detection = min(max_conf_detections,
                                        key=lambda det: ((det.xyxy[0][0]+det.xyxy[0][2])/2 - center_x)**2 +
                                        ((det.xyxy[0][1]+det.xyxy[0][3])/2 - center_y)**2)

                x1, y1, x2, y2 = closest_detection.xyxy[0].tolist()
                self.target_object.ordinate = (y1+y2)/2
                self.target_object.abscissa = (x1+x2)/2
                self.target_object.name = model.names[int(  # comment this for yolo nncn
                    detection.cls[0].item())]
                self.target_object.coordinates = [x1, y1, x2, y2]
       # self.target_object.ordinate =


# Create controller instance
controller = StateControl()
controller.handle_detecting()
