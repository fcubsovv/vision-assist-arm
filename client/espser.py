import serial


class ESP:
    ser : serial.Serial
    
    def __init__(self, path : str, baud : int):
        self.ser = serial.Serial(path, baud, timeout=1)
        
    
    def rotate_motor(self, ids : str, angle : int, aps: int):
        clockwise = True
        if (angle < 0):
            clockwise = False
            angle *= -1;
        self.ser.write(bytes('a' + ids + 'b' + str(angle) + 'a' + str(aps) + 'c' + ('1' if clockwise else '0') + 'e', 'utf-8'))
        
               
    def get_motor_angle(self, id : int):
        self.ser.write(bytes('g' + str(id) + 'e', 'utf-8'))
        lb = self.ser.read(1)
        hb = self.ser.read(1)
        angle = ord(hb) * 256 + ord(lb)
        return angle
    
    
    def infinity_moving(self, ids: str, aps: int, clockwize: bool):
        self.ser.write(bytes('i' + ids + 'a' + str(aps) + 'c' + ('1' if clockwize else '0') + 'e', 'utf-8'))
        
    
    def stop(self, ids: str):
        self.rotate_motor(ids, 0, 100);

    
if __name__ == '__main__':
    esp = ESP('/dev/ttyS0', 115200)
    while True:
        print(esp.get_motor_angle(0))
