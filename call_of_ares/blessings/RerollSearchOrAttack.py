from call_of_ares.abstract.Blessing import Blessing


class RerollSearchOrAttack(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Re-roll a SEARCH or ATTACK roll'

    def use(self, die):
        die.roll()
        self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return {'ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN'}

    def get_valid_dice(self):
        # Any die is valid
        return None
