from call_of_ares.abstract.MinorPower import MinorPower


class Influence(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 2
        self.NAME = 'INFLUENCE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.drawn_dice = []

    def get_description(self):
        return ('(%s) %s\n'
                'Roll: %i\n'
                '\n'
                'Draw 2 dice. Choose 1 of them, and set it to any value. Move'
                ' the other to your SPENT pool.'
                % (self.hero.NAME, self.NAME, self.required_roll))

    def _use(self, die):
        """
        Draw two dice. Choose one and set it to any value. Place the other in
        your spent pool.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type,
                                        self.required_roll,
                                        is_hit=False)
        if result:
            # Draw two dice
            self.drawn_dice = self.player.draw_dice(2)  # puts both in ready_pool
            self.ui.display_influence_text()

            # Set one die to any value
            if len(self.drawn_dice) > 0:
                validated_input = self.ui.prompt_from_list(
                    self.drawn_dice,
                    'Drawn dice (to SET):',
                    'Select a drawn die to SET (other is discarded)',
                    cancel_effect='FORCE'
                )
                if validated_input is None:  # turn timed out
                    validated_input = 0
                die_to_set = self.drawn_dice[validated_input]
                value = self.ui.prompt_set_die(die_to_set, cancel_effect='FORCE')
                if value is None:  # turn timed out
                    value = 6
                die_to_set.set(value)
                die_to_set.set_is_drawn(True)  # always consume for lower amount
                # Remove the other from your ready pool
                rmv_die = next((die for die in self.drawn_dice
                                if die is not die_to_set), None)
                if rmv_die is not None:  # could maybe run out of dice entirely?
                    rmv_die.consume(-1)

        self.drawn_dice = []  # reset this. doesn't really matter
        return result
