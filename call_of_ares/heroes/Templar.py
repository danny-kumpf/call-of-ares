from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.FerventWorship import FerventWorship
from call_of_ares.hero_actions.major_powers.DeterminedAttack import DeterminedAttack
from call_of_ares.graphics.BoardGraphic import BoardGraphic


class Templar(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'TEMPLAR'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 7
        self.MOVES = (1, 2, 2, 3, 4, 4)
        self.RED = 3
        self.BLUE = 4
        self.minor_power = FerventWorship(self)
        self.major_power = DeterminedAttack(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True
        self.link_graphic()

