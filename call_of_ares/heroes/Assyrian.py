from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.Influence import Influence
from call_of_ares.hero_actions.major_powers.BowOfPower import BowOfPower


class Assyrian(Hero):
    def __init__(self, player, position=(0, 0)):
        self.NAME = 'ASSYRIAN'  # need to call before super()
        super().__init__(player, position)
        self.BASE_HEALTH = 7
        self.MOVES = (1, 2, 3, 3, 4, 4)
        self.RED = 5
        self.BLUE = 3
        self.minor_power = Influence(self)
        self.major_power = BowOfPower(self)
        self.health = self.BASE_HEALTH
        self.link_graphic()
