from project.constants import Constants
from project.get_frame_function import get_annotated_frame

frame_data = get_annotated_frame()[0]
height, width = frame_data.shape[:2]


class Image:
    image_size = Constants.image_size
    height = height
    width = width
    center_x = width // 2
    center_y = height // 2
