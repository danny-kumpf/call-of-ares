from call_of_ares.abstract.Die import Die
import call_of_ares.misc.DicePurchasing as dp


class RedDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'RED'
        self.PURCHASE_COST = 3
        self.MONEY = 2
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'ATTACK'}
        self.upgrades = [dp.RedIntoYellow(self)]
        #self.link_graphic()
