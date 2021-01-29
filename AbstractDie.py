from Consumable import Consumable
import random


class AbstractDie(Consumable):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.set_to = None
        self.text = None

        # Subclasses implement these
        self.NAME = None
        self.PURCHASE_COST = None
        self.FAIL_MONEY = None
        self.SUCCESS_MONEY = None
        self.modifier = None

    def use(self):
        action = self.ui.prompt_action(self.action_validity)
        result = action.use(self)
        if result >= 0:
            self.consume(result)

    def consume(self, result):
        """
        What happens to dice right after they are used?
        :return:
        """
        self.set_to = None
        self.set_text()
        self.player.actions.remove(self)
        if result == 1:
            self.player.purchase_pool_success.append(self)
        elif result == 0:
            self.player.purchase_pool_fail.append(self)

    def set_value(self, value):
        self.set_to = value
        self.set_text()

    def get_value(self):
        return (self.set_to if self.set_to is not None
                else self.modifier + random.randint(1, 6))

    def set_text(self):
        val = '' if self.set_to is None else '(Value = %i)' % self.set_to
        self.text = '%s Die %s' % (self.NAME, val)

    def action_validity(self, action):
        """
        What kind of actions can this die be used for?
        :param action:
        :return:
        """
        return (action.PHASE == 'DICE_ACTION'
                and self.NAME in action.get_valid_dice())
