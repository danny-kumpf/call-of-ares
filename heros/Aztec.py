from AbstractHero import AbstractHero
from minor_powers.Atlatl import Atlatl

class Aztec(AbstractHero):
    def __init__(self, position, player=None):
        self.NAME = 'AZTEC'
        self.MOVES = (1, 2, 3, 4, 5, 6)
        self.RED = 2
        self.BLUE = 2
        self.YELLOW = 5
        self.GREEN = None
        self.health = 4
        self.MINOR_POWER = Atlatl
        self.MAJOR_POWER = None
        self.position = position
        self.player = player
