from AbstractDie import AbstractDie


class YellowDie(AbstractDie):
    def __init__(self, master, ui, player):
        super().__init__(master, ui, player)
        self.NAME = 'YELLOW'
        self.PURCHASE_COST = 5
        self.FAIL_MONEY = 3
        self.SUCCESS_MONEY = 3
        self.set_to = None
        self.set_text()

    def use(self):
        hero = self.ui.prompt_hero()
        resolved = hero.minor_power(self)
        if resolved:
            self.spend()
