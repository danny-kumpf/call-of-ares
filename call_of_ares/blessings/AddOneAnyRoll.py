from call_of_ares.abstract.Blessing import Blessing


class AddOneAnyRoll(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Add one to any die roll'

    def use(self, die):
        die.value += 1
        self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die is valid
        return None
