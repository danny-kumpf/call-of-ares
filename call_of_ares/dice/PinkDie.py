from call_of_ares.abstract.Die import Die


class PinkDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'PINK'
        self.PURCHASE_COST = 14
        self.MONEY = 0
        self.set_text()
        self.modifier = 1
        self.BASE_VALID_ROLL_TYPES = {
            'MOVE', 'SEARCH_CROWN', 'SEARCH_ARTIFACT', 'ATTACK', 'SEARCH_ALTAR',
            'MINOR_POWER', 'MAJOR_POWER'
        }
        self.upgrades = []
        #self.link_graphic()