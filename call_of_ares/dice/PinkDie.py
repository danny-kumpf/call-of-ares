from call_of_ares.abstract.Die import Die


class PinkDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'PINK'
        self.PURCHASE_COST = 10
        self.FAIL_MONEY = 3
        self.SUCCESS_MONEY = 0
        self.set_text()
        self.modifier = 1
