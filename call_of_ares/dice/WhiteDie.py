from call_of_ares.abstract.Die import Die


class WhiteDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'WHITE'
        self.PURCHASE_COST = 0
        self.UPGRADE_COST = 3
        self.FAIL_MONEY = 2
        self.SUCCESS_MONEY = 1
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'MOVE'}

