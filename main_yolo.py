import cv2
import time
import RPi.GPIO as GPIO
from project.robot import Robot
import threading

#if the exeption button is pressed everything stops
GPIO_INPUT = 25
GPIO.setwarnings(False) 
GPIO.setmode(GPIO.BCM) 
GPIO.setup(GPIO_INPUT, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
stop=threading.Event()

def exeption_button():
	try:
	    while True:  # Run forever
	        if GPIO.input(GPIO_INPUT) == GPIO.HIGH:
	            stop.set()
	            GPIO.cleanup()
	            raise KeyboardInterrupt
	        
	except KeyboardInterrupt:
	        stop.set()
	        GPIO.cleanup()



t_exeption_button = threading.Thread(target=exeption_button)
t_exeption_button.start()

bobot = Robot()

def main():
    while not stop.is_set():
        
        bobot.state_control.execute_state()


if __name__ == "__main__":
    main()
