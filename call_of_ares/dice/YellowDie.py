from call_of_ares.abstract.Die import Die
import call_of_ares.misc.DicePurchasing as dp


class YellowDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'YELLOW'
        self.PURCHASE_COST = 7
        self.MONEY = 3
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'SEARCH_ALTAR', 'MINOR_POWER'}
        restricted = player is None or player.victory_tokens == 0
        self.upgrades = [
            dp.YellowIntoGreen(self, restricted=restricted)
        ]
        #self.link_graphic()
