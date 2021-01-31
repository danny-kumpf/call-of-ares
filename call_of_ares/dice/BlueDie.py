from call_of_ares.abstract.AbstractDie import AbstractDie


class BlueDie(AbstractDie):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'BLUE'
        self.PURCHASE_COST = 1
        self.FAIL_MONEY = 2
        self.SUCCESS_MONEY = 1
        self.set_text()
        self.modifier = 0


