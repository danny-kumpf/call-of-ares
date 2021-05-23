from call_of_ares.abstract.Artifact import Artifact


class SetDie(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Artifact: Set a die to any value'

    def _use(self, die):
        value = self.ui.prompt_set_die(die, cancel_effect=None)
        if value is not None:
            die.set_value(value)
            self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die color is valid
        return None
