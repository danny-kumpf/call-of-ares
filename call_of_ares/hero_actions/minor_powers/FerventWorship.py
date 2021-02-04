from call_of_ares.abstract.MinorPower import MinorPower


class FerventWorship(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 2
        self.hero = hero
        self.NAME = 'FERVENT WORSHIP'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.drawn_dice = []

    def use(self, die):
        """
        Take an available blessing card. You may move this hero one space.
        :param die:
        :return:
        """
        roll, result = die.perform_roll('MINOR_POWER', self.required_roll)
        if result:
            # Take a blessing
            validated_input = self.ui.prompt_blessing(
                self.master.available_blessings,
                cancel_effect='FORCE'
            )
            blessing = self.master.available_blessings[validated_input]
            self.player.add_blessing(blessing)

            # Move 1
            self.hero.move.use(max_move=1)

        return result

    def validity_fn(self, die):
        """
        Return True only for those dice we just drew
        :param die:
        :return:
        """
        return die in self.drawn_dice
