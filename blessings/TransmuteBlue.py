from Blessing import Blessing
from DiceAction import DiceAction
from actions.Attack import Attack


class TransmuteBlue(DiceAction, Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'DICE_ACTION'
        self.text = 'Blessing: Use a BLUE die to ATTACK'

    def use(self, die):
        action = self.ui.prompt_action(self.action_validity)
        resolved = action.use(die)
        if resolved:
            self.consume()
        return resolved

    def get_valid_dice(self):
        return {'BLUE'}

    def action_validity(self, action):
        return isinstance(action, Attack)


