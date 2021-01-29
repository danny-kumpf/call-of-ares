from AbstractHero import AbstractHero
from minor_powers.Atlatl import Atlatl
from major_powers.SpurOn import SpurOn


class Aztec(AbstractHero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'AZTEC'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 5
        self.MOVES = (1, 2, 3, 4, 5, 6)
        self.RED = 1
        self.BLUE = 1
        self.YELLOW = 1
        self.GREEN = None
        self.MINOR_POWER = Atlatl(self)
        self.MAJOR_POWER = SpurOn(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True



