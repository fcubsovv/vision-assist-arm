from project.constants import Constants
from project.get_frame_function import get_annotated_frame
import math

frame_data = get_annotated_frame()[0]
height, width = frame_data.shape[:2]

class Image:
    height = height
    width = width
    diagonal_length = math.sqrt(height**2 + width**2)
    center_x = width // 2
    center_y = height // 2
    diagonal_fov_deg = 78
    
    # Calculate FOVs immediately
    _diagonal_fov_rad = math.radians(diagonal_fov_deg)
    width_fov_rad = 2 * math.atan(math.tan(_diagonal_fov_rad / 2) * (width / diagonal_length))
    height_fov_rad = 2 * math.atan(math.tan(_diagonal_fov_rad / 2) * (height / diagonal_length))