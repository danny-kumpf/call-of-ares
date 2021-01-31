from call_of_ares.abstract.Blessing import Blessing
from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.hero_actions.Attack import Attack


class BlueAsAttack(DiceAction, Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'DICE_ACTION'
        self.text = 'Blessing: Use a BLUE die to ATTACK'

    def use(self, die):
        action = self.ui.prompt_action(self.action_validity)
        result = action.use(die)
        if result >= 0:
            self.consume()
        return result

    def get_valid_dice(self):
        return {'BLUE'}

    def action_validity(self, action):
        return isinstance(action, Attack) and not action.is_restricted


