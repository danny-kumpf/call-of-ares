from call_of_ares.abstract.Blessing import Blessing


class RerollAnyDie(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Reroll any die roll'
        self.link_graphic('blessing_reroll_any.png')

    def get_description(self):
        return ('%s\n'
                '\n'
                'Reroll any die.'
                % (self.NAME))

    def _use(self, die):
        die.roll()
        self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die is valid
        return None
