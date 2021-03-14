from call_of_ares.abstract.Blessing import Blessing


class CycleDie(Blessing):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Blessing: Draw a die and then discard a die'
        self.PHASE = 'PLAYER_ACTION'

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
        """
        Return True only for those dice we just drew
        :param die:
        :return:
        """
        return die in self.player.ready_pool


