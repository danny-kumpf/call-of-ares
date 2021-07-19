from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.AdeptAttack import AdeptAttack
from call_of_ares.hero_actions.major_powers.RomanEngineering import RomanEngineering


class Centurion(Hero):
    def __init__(self, player, position=(0, 0)):
        self.NAME = 'CENTURION'  # need to call before super()
        super().__init__(player, position)
        self.BASE_HEALTH = 9
        self.MOVES = (1, 2, 3, 4, 4, 4)
        self.RED = 2
        self.BLUE = 4
        self.minor_power = AdeptAttack(self)
        self.major_power = RomanEngineering(self)
        self.health = self.BASE_HEALTH
        self.link_graphic()



