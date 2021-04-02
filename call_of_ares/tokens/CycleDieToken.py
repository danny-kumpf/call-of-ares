from call_of_ares.abstract.Token import Token


class CycleDieToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'PLAYER_ACTION'
        self.NAME = 'CYCLE DIE TOKEN'
        self.set_text()

    def use(self):
        self.player.draw_dice(1)
        self.ui.display_discard_die()
        die = self.master.get_die(self.player,
                                  self.validity_fn,
                                  cancel_effect='FORCE')
        if die is None:  # turn timed out
            die = self.player.ready_pool[0]
        die.consume(-1)
        self.consume()

    def validity_fn(self, die):
        return die in self.player.ready_pool
