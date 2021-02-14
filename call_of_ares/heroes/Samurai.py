from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.EfficientSkills import EfficientSkills
from call_of_ares.hero_actions.major_powers.TwirlingAttack import TwirlingAttack


class Samurai(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'SAMURAI'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 6
        self.MOVES = (1, 2, 3, 4, 5, 6)
        self.RED = 4
        self.BLUE = 3
        self.minor_power = EfficientSkills(self)
        self.major_power = TwirlingAttack(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True
        self.link_graphic()



