from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.MightyJavelin import MightyJavelin
from call_of_ares.hero_actions.major_powers.Fortitude import Fortitude


class Centurion(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'CENTURION'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 6
        self.MOVES = (1, 2, 3, 4, 4, 4)
        self.RED = 3
        self.BLUE = 4
        self.minor_power = MightyJavelin(self)
        self.major_power = Fortitude(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True
        self.link_graphic()



