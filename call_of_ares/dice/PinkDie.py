from call_of_ares.abstract.AbstractDie import AbstractDie


class PinkDie(AbstractDie):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'PINK'
        self.PURCHASE_COST = 9
        self.FAIL_MONEY = 3
        self.SUCCESS_MONEY = 0
        self.set_text()
        self.modifier = 1
