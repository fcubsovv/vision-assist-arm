import cv2
import time
import RPi.GPIO as GPIO
from project.robot import Robot
from project.stop_event import stop
from project.constants import Constants
from project.position_control import esp
import threading

# if the exeption button is pressed everything stops
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(Constants.PINS.GPIO_INPUT_EXCEPTION_BUTTON,
           GPIO.IN, pull_up_down=GPIO.PUD_DOWN)


def exception_button():
    try:
        while True:
            if GPIO.input(Constants.PINS.GPIO_INPUT_EXCEPTION_BUTTON) == GPIO.HIGH:
                stop.set()
                GPIO.cleanup()
                cv2.destroyAllWindows()
                esp.stop('012')
                raise KeyboardInterrupt
            time.sleep(1)
    except:
        cv2.destroyAllWindows()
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
