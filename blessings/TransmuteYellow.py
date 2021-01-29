from Blessing import Blessing
from DiceAction import DiceAction
from actions.MajorPower import MajorPower


class TransmuteYellow(DiceAction, Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'DICE_ACTION'
        self.text = 'Blessing: Use a YELLOW die for a MAJOR POWER'

    def use(self, die):
        action = self.ui.prompt_action(self.action_validity)
        resolved = action.use(die)
        if resolved:
            self.consume()
        return resolved

    def get_valid_dice(self):
        return {'YELLOW'}

    def action_validity(self, action):
        return isinstance(action, MajorPower)

