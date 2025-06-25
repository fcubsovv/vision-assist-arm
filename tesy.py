from ESP import ESP
esp =  ESP('/dev/ttyS0', 115200)
esp.infinity_moving('012', 90, True)
print(esp.get_motor_angle(0))
esp.stop('012')


