from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.Sacrifice import Sacrifice
from call_of_ares.hero_actions.major_powers.PushThroughThePain import PushThroughThePain


class Celt(Hero):
    def __init__(self, player, position=(0, 0)):
        self.NAME = 'CELT'  # need to call before super()
        super().__init__(player, position)
        self.BASE_HEALTH = 14
        self.MOVES = (2, 2, 3, 3, 4, 4)
        self.RED = 3
        self.BLUE = 3
        self.minor_power = Sacrifice(self)
        self.major_power = PushThroughThePain(self)
        self.health = self.BASE_HEALTH
        self.link_graphic()

    def un_restrict_all(self):
        super().un_restrict_all()
        self.major_power.dice_used_this_turn = []
