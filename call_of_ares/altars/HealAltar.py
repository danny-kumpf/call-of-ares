from call_of_ares.abstract.Altar import Altar


class HealAltar(Altar):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'MinorAltar'
        self.text = 'Minor Altar: Heal a hero to full health'
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 2

    def use(self):
        hero = self.ui.prompt_hero()
        hero.heal()
        self.consume()
