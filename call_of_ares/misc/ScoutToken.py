from call_of_ares.abstract.Token import Token


class ScoutToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'PLAYER_ACTION'
        self.NAME = 'SCOUT TOKEN'
        self.set_text()

    def use(self):
        hero = self.ui.prompt_hero()
        result = hero.move.use(max_move=1)
        if result >= 0:
            self.consume()
