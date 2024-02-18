from call_of_ares.abstract.MinorPower import MinorPower


class FerventWorship(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 2
        self.NAME = 'FERVENT WORSHIP'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.N_BLESSINGS = 2

    def get_description(self):
        return ('(%s) %s\n'
                'Roll: %i\n'
                '\n'
                'Gain %i BLESSINGS. You may still gain a BLESSING this turn'
                ' as a HIT reward.'
                % (self.hero.NAME, self.NAME, self.required_roll,
                   self.N_BLESSINGS))

    def _use(self, die):
        """
        Take two available blessing cards.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type,
                                        self.required_roll,
                                        is_hit=False)

        if result:
            for i in range(self.N_BLESSINGS):
                self.ui.display_fervent_worship(i, self.N_BLESSINGS)

                # Take a blessing
                if len(self.master.available_blessings) > 0:
                    validated_input = self.ui.prompt_from_list(
                        self.master.available_blessings,
                        'Available Blessings (for %s):' % self.NAME,
                        'Take a Blessing (%i/%i)' % (i+1, self.N_BLESSINGS),
                        cancel_effect='FORCE'
                    )
                    if validated_input is None:  # turn timed out
                        validated_input = 0

                    blessing = self.master.available_blessings[validated_input]
                    self.master.draw_blessing_from_supply(self.player, blessing)

        return result