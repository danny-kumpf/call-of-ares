from call_of_ares.abstract.Die import Die


class YellowDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'YELLOW'
        self.PURCHASE_COST = 6
        self.UPGRADE_COST = 5
        self.MONEY = 3
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'SEARCH_ALTAR', 'MINOR_POWER'}
