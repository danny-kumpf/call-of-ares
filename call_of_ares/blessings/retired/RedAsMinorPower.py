from call_of_ares.abstract.Blessing import Blessing
from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.abstract.MinorPower import MinorPower


class RedAsMinorPower(DiceAction, Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'DICE_ACTION'
        self.text = 'Blessing: Use a RED die for a MINOR POWER'

    def _use(self, die):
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
        return {'RED'}

    def action_validity(self, action):
        return isinstance(action, MinorPower) and not action.is_restricted

