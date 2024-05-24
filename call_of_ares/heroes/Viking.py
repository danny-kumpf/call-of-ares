from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.Pillage import Pillage
from call_of_ares.hero_actions.major_powers.ValiantCharge import ValiantCharge


class Viking(Hero):
    def __init__(self, player, position=(0, 0)):
        self.NAME = 'VIKING'  # need to call before super()
        super().__init__(player, position)
        self.BASE_HEALTH = 10
        self.MOVES = (1, 3, 3, 3, 3, 4)
        self.RED = 2
        self.BLUE = 3
        self.minor_power = Pillage(self)
        self.major_power = ValiantCharge(self)
        self.health = self.BASE_HEALTH
        self.link_graphic()
