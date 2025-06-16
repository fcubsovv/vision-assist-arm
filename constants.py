from ultralytics import YOLO


class Constants:
    model = YOLO("yolov8n_ncnn_model")
    tolerance = 40
    angle_tolerance = 3  # in degrees
    image_size = 160
