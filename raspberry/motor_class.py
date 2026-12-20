class Motor:
    def __init__(self, num):
        self.num = num
    def get_angle(self):
        pass
    
    def set_angle(self, angle: int):
        pass
    
    def set_infinity(self, ap: int):
        pass

Motors = {
    'base': Motor(1),
    'shoulder': Motor(2),
    'elbow': Motor(3),
    'gripper': Motor(4)
}