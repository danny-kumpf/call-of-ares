from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.GiftOfTheNile import GiftOfTheNile
from call_of_ares.hero_actions.major_powers.SturdyBow import SturdyBow


class Egyptian(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'EGYPTIAN'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 5
        self.MOVES = (2, 2, 3, 4, 4, 5)
        self.RED = 5
        self.BLUE = 3
        self.minor_power = GiftOfTheNile(self)
        self.major_power = SturdyBow(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True
        self.link_graphic()



