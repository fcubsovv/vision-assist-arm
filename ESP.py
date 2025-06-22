import serial


class ESP:
    def get_angle(self, id:str):
        print(f'get angle of {id}')
        return 78
    def rotate_motor(self, id: str, angle: int):
        print("self.ser.write(bytes(id + 'b' + str(angle) + 'e', 'utf-8'))")
    def infinity_moving(self, id:str,vpravo:bool):
        print(f"infinity moving {id} vpravo:{vpravo}")
    def turn_to_angle(self, id:str, angle):
        print(f"turn motor {id} on angle {angle}")

if __name__ == '__main__':
    esp = ESP('/dev/ttyS0', 115200)
    esp.rotate_motor(0, 900)
