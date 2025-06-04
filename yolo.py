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

# states declaration
@enum.unique
class States(enum.IntEnum):
    IDLE = 0
    LISTENING = auto()
    DETECTING = auto()
    ADJUSTMENT = auto()
    MOVING = auto()
    GRIPPING = auto()
    DELIVERING = auto()
    ERROR = auto()

class TargetObject():
    def __init__(self, object_name = "glasses", object_ordinate = None, object_abscissa =None):
        self.name = object_name
        self.ordinate = object_ordinate
        self.abscissa = object_abscissa
    def change_ordinate(self,speed = 1):
        self.ordinate+=speed
    def change_abscissa(self,speed = 1):
        self.abscissa+=speed

class StateControl:
    def __init__(self):
        self.state = States.IDLE
        self.target_object = TargetObject()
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
    
    def handle_detecting(self):
        model.set_classes([self.target_object.name])
        while True:
            # Capture a frame from the camera
            frame = picam2.capture_array()
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) # from bgr to rgb
            
            # Run YOLO model on the captured frame and store the results
            results = model(frame_rgb, imgsz=320)
            
            # Output the visual detection data
            annotated_frame = results[0].plot()
            
            # Get inference time
            inference_time = results[0].speed['inference']
            fps = 1000 / inference_time  # Convert to milliseconds
            text = f'FPS: {fps:.1f}'

            # Define font and position
            font = cv2.FONT_HERSHEY_SIMPLEX
            text_size = cv2.getTextSize(text, font, 1, 2)[0]
            text_x = annotated_frame.shape[1] - text_size[0] - 10  # 10 pixels from the right
            text_y = text_size[1] + 10  # 10 pixels from the top

            # Draw the text on the annotated frame
            cv2.putText(annotated_frame, text, (text_x, text_y), font, 1, (255, 255, 255), 2, cv2.LINE_AA)

            # Display the resulting frame
            cv2.imshow("Camera", annotated_frame)

            # Exit the program if q is pressed
            if cv2.waitKey(1) == ord("q"):
                break

        # Close all windows
        cv2.destroyAllWindows()
    
    def handle_adjustment(self):
        pass
    
    def handle_moving(self):
        pass
    
    def handle_gripping(self):
        pass
    
    def handle_delivering(self):
        pass
    
    def handle_error(self):
        pass

    def transition_to(self, next_state):
        print(f"Transitioning from {self.state.name} to {next_state.name}")
        self.state = next_state

# Create controller instance
controller = StateControl()
controller.handle_detecting()

