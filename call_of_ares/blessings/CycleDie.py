from call_of_ares.abstract.Blessing import Blessing


class CycleDie(Blessing):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Blessing: Draw a die and then discard a die'
        self.PHASE = 'PLAYER_ACTION'
        self.link_graphic('blessing_cycle.png')

    def get_description(self):
        return ('%s\n'
                '\n'
                'Draw 1 die, and then move 1 die from your READY pool to your'
                ' SPENT pool.'
                % (self.NAME))

    def _use(self):
        drawn = self.player.draw_dice(1)
        if len(drawn) > 0:
            self.ui.display_discard_die()
            validated_input = self.ui.prompt_from_list(
                self.player.ready_pool,
                'Your dice (to DISCARD):',
                'Select a die to DISCARD',
                cancel_effect='FORCE',
                discard=True
            )
            if validated_input is None:
                validated_input = 0
            die = self.player.ready_pool[validated_input]
            die.consume(-1)
            self.consume()
        else:
            self.ui.display_no_targets(self)

    def validity_fn(self, die):
        """
        Return True only for those dice we just drew
        :param die:
        :return:
        """
        return die in self.player.ready_pool
