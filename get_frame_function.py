# gets image, returns frame
import cv2
from .constants import Constants
image_size = Constants.image_size
cap = cv2.VideoCapture(0)
model = Constants.model
# returns annotated_frame and results[0].boxes


def get_annotated_frame():
    _, frame = cap.read()
    contrast = 1
    brightness = 0
    contrast = cv2.convertScaleAbs(frame, alpha=contrast, beta=brightness)
    results = model(contrast, imgsz=image_size)
    annotated_frame = contrast.copy()
    

    return annotated_frame, results[0], results[0].boxes
