from call_of_ares.abstract.Artifact import Artifact


class CycleThreeDice(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Draw three dice and then discard three dice'
        self.PHASE = 'PLAYER_ACTION'

    def _use(self):
        self.player.draw_dice(3)
        for i in range(3):
            self.ui.display_discard_die(i+1, 3)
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
