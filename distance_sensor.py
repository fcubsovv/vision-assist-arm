#ultrasonic sensor code// returns distance in mm
import RPi.GPIO as GPIO
import time
GPIO.setmode(GPIO.BCM)

GPIO_TRIG = 23
GPIO_ECHO = 24

GPIO.setup(GPIO_TRIG, GPIO.OUT)
GPIO.setup(GPIO_ECHO, GPIO.IN)

sonic_speed_millimetres = 343200

def get_distance():
    GPIO.output(GPIO_TRIG, True)
    #if start the file independently uncomment this:
    time.sleep(0.00001) 
    GPIO.output(GPIO_TRIG, False)
    
    StartTime = time.time()
    StopTime = time.time()
    
    while GPIO.input(GPIO_ECHO) == 0:
        StartTime = time.time()
        
    while GPIO.input(GPIO_ECHO) == 1:
        StopTime = time.time()
    
    DeltaT = StopTime - StartTime
    
    distance = DeltaT* sonic_speed_millimetres/2
    
    return distance

def cleanup():
    GPIO.cleanup()
    
    
if __name__ == '__main__':# to run directly the script using: sudo python ultrasonic_distance.py
    try:
        while True:
            dist = get_distance()
            print(f"dist = {dist:.1f} mm")
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stop")
        cleanup()
        


    
    
    
