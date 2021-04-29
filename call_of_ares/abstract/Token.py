from call_of_ares.abstract.Consumable import Consumable


class Token(Consumable):
    def __init__(self, player, n):
        super().__init__(player)
        self.PHASE = None
        self.NAME = None
        self.text = None
        self.num_left = n

    def use(self, *args):
        pass

    def consume(self, n=1):
        self.num_left -= n
        self.set_text()
        self.ui.display_consume(self, n)
        if self.num_left <= 0:
            self.player.tokens.remove(self)
            del self

    def set_text(self):
        self.text = 'Use %s (%i remaining)' % (self.NAME, self.num_left)

    def add_tokens(self, n):
        self.num_left += n
        self.set_text()
