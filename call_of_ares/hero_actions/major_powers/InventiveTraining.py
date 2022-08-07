from call_of_ares.abstract.MajorPower import MajorPower


class InventiveTraining(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'INVENTIVE TRAINING'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.drawn_dice = []
        self.uses_this_turn = 0
        self.N_DICE = 3

    def get_description(self):
        return ('(%s) %s\n'
                '          Roll: %i\n'
                'Used this turn: %i\n'
                '\n'
                'Draw %i dice, and then move one of them to your SPENT pool.'
                ' You may not use this power more than twice per turn.'
                % (self.hero.NAME, self.NAME, self.required_roll,
                   self.uses_this_turn, self.N_DICE))

    def _use(self, die):
        """
        Draw three dice. Choose one and move it to your spent pool.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type,
                                        self.required_roll,
                                        is_hit=False)
        if result:
            self.uses_this_turn += 1
            if self.uses_this_turn >= 2:
                self.is_restricted = True

            # Draw three dice
            self.drawn_dice = self.player.draw_dice(self.N_DICE)  # puts in ready_pool

            # Move one die to spent pool
            if len(self.drawn_dice) == self.N_DICE:
                self.ui.display_discard_die()
                validated_input = self.ui.prompt_from_list(
                    self.drawn_dice,
                    'Drawn dice (to DISCARD)',
                    'Select a drawn die to DISCARD',
                    cancel_effect='FORCE',
                    discard=True
                )
                if validated_input is None:  # turn timed out
                    validated_input = 0
                rmv_die = self.drawn_dice[validated_input]
                rmv_die.consume(-1)
            else:
                rmv_die = None

            # Mark the dice as drawn
            for die in self.drawn_dice:
                if die is not rmv_die:
                    die.set_is_drawn(True)

        self.drawn_dice = []  # reset this. doesn't really matter
        return result
