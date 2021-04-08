from call_of_ares.abstract.Die import Die


class RedDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'RED'
        self.PURCHASE_COST = 2
        self.UPGRADE_COST = 4
        self.FAIL_MONEY = 4
        self.SUCCESS_MONEY = 2
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'ATTACK'}


