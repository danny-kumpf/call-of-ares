from call_of_ares.abstract.AbstractDie import AbstractDie


class RedDie(AbstractDie):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'RED'
        self.PURCHASE_COST = 2
        self.FAIL_MONEY = 4
        self.SUCCESS_MONEY = 2
        self.set_text()
        self.modifier = 0


