from AbstractDie import AbstractDie


class BlueDie(AbstractDie):
    def __init__(self, master, ui, player):
        super().__init__(master, ui, player)
        self.NAME = 'BLUE'
        self.PURCHASE_COST = 1
        self.FAIL_MONEY = 2
        self.SUCCESS_MONEY = 1
        self.set_to = None
        self.set_text()

    def use(self):
        hero = self.ui.prompt_hero()
        resolved = hero.search(self)
        if resolved:
            self.spend()

