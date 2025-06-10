#ultrasonic sensor code// returns distance in mm
import RPi.GPIO as GPIO
import time
GPIO.setmode(GPIO.BCM)

GPIO_TRIG = 23
GPIO_ECHO = 24

GPIO.setup(GPIO_TRIG, GPIO.OUT)
GPIO.setup(GPIO_ECHO, GPIO.IN)

#constants
maximum_distance_millimetres = 2000#default 150sm; change the range if needed
sonic_speed_millimetres = 343200
num_of_measurements = 20#default is 5,  it's reasonable to do 10 and more

def get_distance_single():
    #impulse
    GPIO.output(GPIO_TRIG, True)
    time.sleep(0.00001) 
    GPIO.output(GPIO_TRIG, False)
    
    StartTime = time.time()
    StopTime = time.time()
    TimeOut = round((maximum_distance_millimetres*2)/sonic_speed_millimetres, 5)
    distance = None
    
            
    while GPIO.input(GPIO_ECHO) == 0:
        StartTime = time.time()
        if time.time() - StartTime >= TimeOut:
            return None
                
    while GPIO.input(GPIO_ECHO) == 1:
        StopTime = time.time()
        if time.time() - StartTime >= TimeOut:
            return None
    
    
    DeltaT = StopTime - StartTime
    
    distance = round(DeltaT*sonic_speed_millimetres/2,3)
    
    return distance

def cleanup():
    GPIO.cleanup()
    
def get_distance():
    measurements = []
    for i in range(0,num_of_measurements):
        measurement = get_distance_single()
        if measurement is not None:
           measurements.append(measurement)
        time.sleep(0.0001)
    #measurements = filter(lambda x: x is not None, measurements)
    return measurements
    
    
rez = get_distance()
print(rez)
print(len(rez))


    

        


    
    
    
