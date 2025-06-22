import cv2
import time
import RPi.GPIO as GPIO
from project.robot import Robot
from project.stop_event import stop
import threading

#if the exeption button is pressed everything stops
GPIO_INPUT = 25
GPIO.setwarnings(False) 
GPIO.setmode(GPIO.BCM) 
GPIO.setup(GPIO_INPUT, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)


def exception_button():
    try:
        while True:  # Run forever
            print("thread")
            if GPIO.input(GPIO_INPUT) == GPIO.HIGH:
                stop.set()
                GPIO.cleanup()
                cv2.destroyAllWindows()
                raise KeyboardInterrupt
            time.sleep(1)
    except KeyboardInterrupt:
        stop.set()
        GPIO.cleanup()

t_exception_button = threading.Thread(target=exception_button)
t_exception_button.start()

bobot = Robot()

def main():
    while not stop.is_set():
        print('bobot')
        bobot.state_control.execute_state()

if __name__ == "__main__":
    main()