from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.major_powers.EfficientSkills import EfficientSkills
from call_of_ares.hero_actions.minor_powers.TwirlingAttack import TwirlingAttack


class Samurai(Hero):
    def __init__(self, player, position=(0, 0)):
        self.NAME = 'SAMURAI'  # need to call before super()
        super().__init__(player, position)
        self.BASE_HEALTH = 10
        self.MOVES = (1, 2, 3, 4, 5, 6)
        self.RED = 3
        self.BLUE = 3
        self.minor_power = TwirlingAttack(self)
        self.major_power = EfficientSkills(self)
        self.health = self.BASE_HEALTH
        self.link_graphic()
