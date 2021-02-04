from call_of_ares.abstract.MinorPower import MinorPower


class Influence(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 2
        self.hero = hero
        self.NAME = 'INFLUENCE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.drawn_dice = []

    def use(self, die):
        """
        Draw two dice. Choose one and set it to any value. Place the other in
        your spent pool.
        :param die:
        :return:
        """
        roll, result = die.perform_roll('MINOR_POWER', self.required_roll)
        if result:
            # Draw two dice
            self.drawn_dice = self.player.draw_dice(2)  # puts both in ready_pool
            self.ui.display_influence_text()

            # Set one die to any value
            die_to_set = self.master.get_die(self.player,
                                             self.validity_fn,
                                             cancel_effect='FORCE')
            value = self.ui.prompt_set_die(die_to_set, cancel_effect='FORCE')
            die_to_set.set_value(value)

            # Remove the other from your ready pool
            for die in self.drawn_dice:
                if die is not die_to_set:
                    self.player.ready_pool.remove(die)
                    self.player.spent_pool.append(die)

        self.drawn_dice = []  # reset this. doesn't really matter
        return result

    def validity_fn(self, die):
        """
        Return True only for those dice we just drew
        :param die:
        :return:
        """
        return die in self.drawn_dice
