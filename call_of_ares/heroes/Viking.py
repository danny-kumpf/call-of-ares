from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.AdeptAttack import AdeptAttack
from call_of_ares.hero_actions.major_powers.ValiantCharge import ValiantCharge


class Viking(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'VIKING'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 6
        self.MOVES = (1, 3, 3, 3, 3, 4)
        self.RED = 2
        self.BLUE = 3
        self.minor_power = AdeptAttack(self)
        self.major_power = ValiantCharge(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True
        self.link_graphic()
