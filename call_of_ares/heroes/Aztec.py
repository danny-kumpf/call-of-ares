from AbstractHero import AbstractHero
from minor_powers.Atlatl import Atlatl
from major_powers.SpurOn import SpurOn
from actions.Attack import Attack
from actions.Move import Move
from actions.Search import Search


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
        self.move = Move(self)
        self.search = Search(self)
        self.attack = Attack(self)
        self.minor_power = Atlatl(self)
        self.major_power = SpurOn(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True



