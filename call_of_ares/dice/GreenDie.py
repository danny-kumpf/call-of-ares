from call_of_ares.abstract.Die import Die
import call_of_ares.misc.DicePurchasing as dp


class GreenDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'GREEN'
        self.PURCHASE_COST = 11
        self.MONEY = 0
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'MAJOR_POWER'}
        self.upgrades = [dp.GreenIntoPink(self)]
        #self.link_graphic()
