from AbstractDie import AbstractDie


class RedDie(AbstractDie):
    def __init__(self, master, ui, player):
        super().__init__(master, ui, player)
        self.NAME = 'RED'
        self.PURCHASE_COST = 2
        self.FAIL_MONEY = 4
        self.SUCCESS_MONEY = 2
        self.set_to = None
        self.set_text()

    def use(self):
        hero = self.ui.prompt_hero()
        resolved = hero.attack(self)
        if resolved:
            self.spend()
