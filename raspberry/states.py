import enum
from enum import auto


@enum.unique
class States(enum.IntEnum):  # states declaration
    IDLE = 0
    LISTENING = auto()
    AIMING = auto()
    MOVING = auto()
    GRIPPING = auto()
    DELIVERING = auto()
    ERROR = auto()


