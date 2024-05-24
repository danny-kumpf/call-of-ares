from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.Atlatl import Atlatl
from call_of_ares.hero_actions.major_powers.SpurOn import SpurOn


class Aztec(Hero):
    def __init__(self, player, position=(0, 0)):
        self.NAME = 'AZTEC'  # need to call before super()
        super().__init__(player, position)
        self.BASE_HEALTH = 9
        self.MOVES = (1, 2, 3, 4, 4, 5)
        self.RED = 4
        self.BLUE = 2
        self.minor_power = Atlatl(self)
        self.major_power = SpurOn(self)
        self.health = self.BASE_HEALTH
        self.link_graphic()



