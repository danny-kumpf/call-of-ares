from call_of_ares.abstract.Consumable import Consumable
from call_of_ares.graphics.TokenGraphic import TokenGraphic


class Token(Consumable):
    def __init__(self, player, n):
        super().__init__(player)
        self.PHASE = None
        self.NAME = None
        self.text = None
        self.graphic = None
        self.num_left = n

    def _use(self, *args, **kwargs):
        pass

    def consume(self, n=1):
        self.num_left -= n
        self.set_text()
        self.ui.display_consume(self, n)
        if self.num_left <= 0:
            #self.player.tokens.remove(self)
            self.is_restricted = True
            #del self

    def set_text(self):
        self.text = 'Use %s (%i remaining)' % (self.NAME, self.num_left)

    def add_tokens(self, n):
        self.num_left += n
        self.is_restricted = self.num_left == 0
        self.set_text()

    def link_graphic(self):
        self.graphic = TokenGraphic(self)
