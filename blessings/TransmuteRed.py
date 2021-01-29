from Blessing import Blessing
from DiceAction import DiceAction
from actions.MinorPower import MinorPower


class TransmuteRed(DiceAction, Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'DICE_ACTION'
        self.text = 'Blessing: Use a RED die for a MINOR POWER'

    def use(self, die):
        action = self.ui.prompt_action(self.action_validity)
        resolved = action.use(die)
        if resolved:
            self.consume()
        return resolved

    def get_valid_dice(self):
        return {'RED'}

    def action_validity(self, action):
        return isinstance(action, MinorPower)

