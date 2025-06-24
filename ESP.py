import serial


class ESP:
    ser: serial.Serial

    def __init__(self, path: str, baud: int):
        self.ser = serial.Serial(path, baud, timeout=1)

    def rotate_motor(self, id: str, angle: int):
        self.ser.write(bytes(id + 'b' + str(angle) + 'e', 'utf-8'))

    def move_motor_with_speed_and_condition(self, id: str, speed: int, condition: bool):
        if condition:
            self.ser.write(bytes(id + 's' + str(speed) + 'e', 'utf-8'))


if __name__ == '__main__':
    esp = ESP('/dev/ttyS0', 115200)
    esp.rotate_motor(0, 900)
