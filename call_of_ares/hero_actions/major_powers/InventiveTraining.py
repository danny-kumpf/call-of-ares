from call_of_ares.abstract.MajorPower import MajorPower


class InventiveTraining(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'INVENTIVE TRAINING'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.drawn_dice = []
        self.uses_this_turn = 0

    def use(self, die):
        """
        Draw three dice. Choose one and move it to your spent pool.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type, self.required_roll)
        if result:
            self.uses_this_turn += 1
            if self.uses_this_turn >= 2:
                self.is_restricted = True

            # Draw three dice
            self.drawn_dice = self.player.draw_dice(3)  # puts in ready_pool

            # Moev one die to spent pool
            self.ui.display_discard_die()
            rmv_die = self.master.get_die(self.player,
                                          self.validity_fn,
                                          cancel_effect='FORCE')
            if rmv_die is None:  # turn timed out
                rmv_die = self.drawn_dice[0]
            rmv_die.consume(-1)

            # Drawn dice should always consume for their (lower) success value
            for die in self.drawn_dice:
                if die is not rmv_die:
                    die.consume_for = 1

        self.drawn_dice = []  # reset this. doesn't really matter
        return result

    def validity_fn(self, die):
        """
        Return True only for those dice we just drew
        :param die:
        :return:
        """
        return die in self.drawn_dice
