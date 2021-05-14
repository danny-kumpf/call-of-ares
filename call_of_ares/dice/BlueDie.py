from call_of_ares.abstract.Die import Die


class BlueDie(Die):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'BLUE'
        self.MONEY = 2
        self.set_text()
        self.modifier = 0
        self.BASE_VALID_ROLL_TYPES = {'SEARCH_CROWN', 'SEARCH_ARTIFACT'}
        #self.link_graphic()