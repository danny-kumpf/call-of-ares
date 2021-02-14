from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.SkyShakingThunder import SkyShakingThunder
from call_of_ares.hero_actions.major_powers.InventiveTraining import InventiveTraining


class Mongol(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'MONGOL'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 6
        self.MOVES = (1, 2, 3, 4, 4, 5)
        self.RED = 4
        self.BLUE = 3
        self.minor_power = SkyShakingThunder(self)
        self.major_power = InventiveTraining(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True
        self.link_graphic()



