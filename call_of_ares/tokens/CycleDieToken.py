from call_of_ares.abstract.Token import Token


class CycleDieToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'PLAYER_ACTION'
        self.NAME = 'CYCLE DIE TOKEN'
        self.set_text()
        self.link_graphic()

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
            self.ui.display_no_targets()
