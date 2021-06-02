from call_of_ares.abstract.Blessing import Blessing


class AddOneAnyRoll(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Add one to any die roll'
        self.link_graphic('blessing_plus_one_any.png')

    def get_description(self):
        return ('%s\n'
                '\n'
                'Add 1 to any die roll.'
                % (self.NAME))

    def _use(self, die):
        die.set_value(die.value + 1)
        self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die is valid
        return None
