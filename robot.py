from project.state_control import StateControl
from project.position_control import PositionControl

class Robot():
    
   def  __init__(self):
       
       self.state_control = StateControl()
       
       self.position_control = PositionControl()