#ultrasonic sensor
#Libraries
import RPi.GPIO as GPIO
import time
 
#GPIO Mode (BOARD / BCM)
GPIO.setmode(GPIO.BCM)
 
#set GPIO Pins
GPIO_TRIGGER = 23
GPIO_ECHO = 24
 
#set GPIO direction (IN / OUT)
GPIO.setup(GPIO_TRIGGER, GPIO.OUT)
GPIO.setup(GPIO_ECHO, GPIO.IN)

#constans
speed_of_sound = 343200 #in millimetres
 
 #redo, should return arr=[].length(5-10) several measurements for better precision
def distance():
    # Send 10us ultrasonic pulse
    GPIO.output(GPIO_TRIGGER, True)
    time.sleep(0.00001)
    GPIO.output(GPIO_TRIGGER, False)
 
    StartTime = time.time()
    StopTime = time.time()
    TimeOut = time.time() + 0.018
 
    # save StartTime
    while GPIO.input(GPIO_ECHO) == 0:
        StartTime = time.time()
 
    # save time of arrival
    while GPIO.input(GPIO_ECHO) == 1:
        StopTime = time.time()
 
    # time difference between start and arrival
    TimeElapsed = StopTime - StartTime
    # distance
    dist = (TimeElapsed * speed_of_sound) / 2
 
    return dist
 
if __name__ == '__main__': #script for running on its own, for the test, redundant if importing, to run: sudo python ultrasonic_distance.py 
    try:
        while True:
            dist = distance()
            print ("Measured Distance = %.1f cm" % dist)# ---.-
            time.sleep(1)
 
        # Reset by pressing CTRL + C
    except KeyboardInterrupt:
        print("Measurement stopped by User")
        GPIO.cleanup()
 
 
