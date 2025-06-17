import cv2
import time
from project.robot import Robot
        
bobot = Robot()

def main():
    while True:
        
        bobot.state_control.execute_state()
            # 2. Check for quit key (optional


if __name__ == "__main__":
    main()
