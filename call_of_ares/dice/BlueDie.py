from call_of_ares.abstract.Die import Die


class BlueDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'BLUE'
        self.PURCHASE_COST = 1
        self.UPGRADE_COST = 2
        self.FAIL_MONEY = 3
        self.SUCCESS_MONEY = 1
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'SEARCH_CROWN', 'SEARCH_ARTIFACT'}


