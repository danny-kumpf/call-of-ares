from Consumable import Consumable


class ScoutToken(Consumable):
    def __init__(self, player, n):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.num_left = n
        self.set_text()

    def use(self):
        hero = self.ui.prompt_hero()
        resolved = hero.move(max_move=1)
        if resolved:
            self.consume()

    def consume(self):
        self.num_left -= 1
        self.set_text()
        if self.num_left == 0:
            self.player.actions.remove(self)

    def set_text(self):
        self.text = 'Use Scout Token (%i remaining)' % self.num_left

    def add_tokens(self, n):
        self.num_left += n
        self.set_text()
