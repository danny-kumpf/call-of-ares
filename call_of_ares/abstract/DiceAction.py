from call_of_ares.abstract.Action import Action


class DiceAction(Action):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'DICE_ACTION'

    def _use(self, die):
        pass

    def get_valid_dice(self):
        """
        What dice can be used to perform this DiceAction?
        :return: set of str
        """
        pass
