import RPi.GPIO as GPIO  # Import Raspberry Pi GPIO library


GPIO_INPUT = 25
GPIO.setwarnings(False)  # Ignore warning for now
GPIO.setmode(GPIO.BCM)  # Use physical pin numbering
# Set pin 10 to be an input pin and set initial value to be pulled low (off)
GPIO.setup(GPIO_INPUT, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

while True:  # Run forever
    if GPIO.input(GPIO_INPUT) == GPIO.HIGH:
        print("Button was pushed!")
