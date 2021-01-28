from AbstractDie import AbstractDie


class PinkDie(AbstractDie):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'PINK'
        self.PURCHASE_COST = 10
        self.FAIL_MONEY = 1
        self.SUCCESS_MONEY = 1
        self.set_text()
        self.modifier = 1
