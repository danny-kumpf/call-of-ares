from call_of_ares.abstract.Blessing import Blessing


class RerollRedOrBlue(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Re-roll a RED or BLUE die'

    def use(self, die):
        die.roll()
        self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        return {'RED', 'BLUE'}
