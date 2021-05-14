from call_of_ares.abstract.Die import Die


class RedDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'RED'
        self.MONEY = 2
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'ATTACK'}
        #self.link_graphic()
