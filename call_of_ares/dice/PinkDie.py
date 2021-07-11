from call_of_ares.abstract.Die import Die


class PinkDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'PINK'
        self.MONEY = 0
        self.set_text()
        self.modifier = 1
        self.BASE_VALID_ROLL_TYPES = {
            'MOVE', 'SEARCH_CROWN', 'SEARCH_ARTIFACT', 'ATTACK', 'SEARCH_ALTAR',
            'MINOR_POWER', 'MAJOR_POWER'
        }
        self.link_graphic()

    def get_description(self):
        desc = super().get_description()
        return desc + '\n\nSpecial: Add 1 to each of this die\'s rolls.'
