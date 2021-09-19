from call_of_ares.abstract.Die import Die


class PinkDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'PINK'
        self.MONEY = 0
        self.set_text()
        self.modifier = 1
        self.BASE_MODIFIER = 1
        self.BASE_VALID_ROLL_TYPES = [
            'MOVE', 'SEARCH_ARTIFACT', 'SEARCH_CROWN', 'ATTACK', 'MINOR_POWER',
            'SEARCH_ALTAR', 'MAJOR_POWER'
        ]
        self.link_graphic()
