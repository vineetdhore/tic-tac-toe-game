from enum import Enum, auto


class GameState(Enum):
    MENU        = auto()
    MODE_SELECT = auto()
    HOW_TO_PLAY = auto()
    PLAYING     = auto()
    RESULT      = auto()
