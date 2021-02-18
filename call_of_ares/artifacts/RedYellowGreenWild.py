from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.abstract.DiceAction import DiceAction


class RedYellowGreenWild(DiceAction, Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'DICE_ACTION'
        self.text = 'Artifact: Use a RED, YELLOW, or GREEN die for any action'

    def use(self, die):
        action = self.master.get_action(self.player,
                                        self.action_validity,
                                        cancel_effect=None)
        if action is None:
            result = -1
        else:
            result = action.use(die)
            if result >= 0:
                self.consume()
        return result

    def get_valid_dice(self):
        return {'RED', 'YELLOW', 'GREEN'}

    def action_validity(self, action):
        return hasattr(action, 'hero') and not action.is_restricted

