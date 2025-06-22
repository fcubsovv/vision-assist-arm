#
from project.stop_event import stop
import RPi.GPIO as GPIO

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
                raise KeyboardInterrupt
            time.sleep(1)
    except KeyboardInterrupt:
        stop.set()
        GPIO.cleanup()
