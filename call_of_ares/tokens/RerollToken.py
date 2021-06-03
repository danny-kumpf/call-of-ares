from call_of_ares.abstract.Token import Token


class RerollToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'FAILED_ROLL'
        self.NAME = 'REROLL TOKEN'
        self.set_text()
        self.link_graphic()

    def get_description(self):
        return ('%s\n'
                '\n'
                'Reroll any die.'
                % (self.NAME))

    def _use(self, die):
        die.roll()  # re-roll the die
        self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die is valid
        return None
