from AbstractDie import AbstractDie


class WhiteDie(AbstractDie):
    def __init__(self, master, ui, player):
        super().__init__(master, ui, player)
        self.NAME = 'WHITE'
        self.PURCHASE_COST = 0
        self.FAIL_MONEY = 2
        self.SUCCESS_MONEY = 1
        self.set_to = None
        self.set_text()

    def use(self):
        hero = self.ui.prompt_hero()
        resolved = hero.move(self)
        if resolved:
            self.spend()
