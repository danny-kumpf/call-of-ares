from call_of_ares.abstract.Consumable import Consumable
import random


class Die(Consumable):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.value = None
        self.text = None

        # Subclasses implement these
        self.NAME = None
        self.PURCHASE_COST = None
        self.FAIL_MONEY = None
        self.SUCCESS_MONEY = None
        self.modifier = None
        self.roll_type = None

    def use(self):
        action = self.master.get_action(self.player, self.dice_action_validity)
        if action is not None:
            result = action.use(self)
            if result >= 0:
                self.consume(result)

    def consume(self, result):
        """
        What happens to dice right after they are used?
        :return:
        """
        self.set_value(None)
        self.player.ready_pool.remove(self)
        if result == 1:
            self.player.purchase_pool_success.append(self)
        elif result == 0:
            self.player.purchase_pool_fail.append(self)

    def perform_roll(self, roll_type, required_roll=0):
        """
        1. Roll this die (or just use its set value)
        2. Allow the user to fail (for non-thresholded rolls)
        3. If fail, prompt any FAILED_ROLL actions
        :return (value, bool):
            The final die value and whether the roll was successful
        """
        self.roll_type = roll_type
        self.get_value()
        if required_roll > 0:
            success = self.value + self.modifier >= required_roll
        else:
            success = self.ui.prompt_non_thresholded_roll(
                self, roll_type, cancel_effect='FAIL')
            if success is None:
                success = 0
        self.ui.display_roll(self, roll_type, required_roll, success)

        while not success:
            used_action = self.on_fail()  # modifies self.value if action used
            if used_action:
                if required_roll > 0:
                    success = self.value + self.modifier >= required_roll
                else:
                    success = self.ui.prompt_non_thresholded_roll(
                        self, roll_type, cancel_effect='FAIL')
                    if success is None:
                        success = 0
                self.ui.display_roll(self, roll_type, required_roll, success)
            else:
                break

        roll = self.value + self.modifier
        self.set_value(None)  # Sets only stay for a SINGLE roll
        self.roll_type = None  # this is only set during a roll

        return roll, success

    def on_fail(self):
        """
        Call this method when a die roll fails. It prompts the user for any
        FAILED_ROLL actions. Modifies self.value
        :return: (bool)
            Whether or not the player used an action on this failed roll.
        """
        action = self.master.get_action(self.player,
                                        self.failed_roll_action_validity)
        if action is not None:
            action.use(self)
            return True
        else:
            return False

    def set_value(self, value):
        self.value = value
        self.set_text()

    def get_value(self):
        if self.value is None:
            self.roll()

    def roll(self):
        self.value = random.randint(1, 6)

    def set_text(self):
        val = '' if self.value is None else '(Value = %i)' % self.value
        self.text = '%s Die %s' % (self.NAME, val)

    def dice_action_validity(self, action):
        """
        What kind of actions can this die be used for?
        :param action:
        :return:
        """
        return (action.PHASE == 'DICE_ACTION'
                and self.NAME in action.get_valid_dice()
                and not action.is_restricted)

    def failed_roll_action_validity(self, action):
        """
        What kind of actions can be used if this die's roll fails?
        :param action:
        :return:
        """
        if action.PHASE != 'FAILED_ROLL':
            valid = False
        else:
            # These two methods are implemented for all FAILED_ROLL actions
            valid_dice = action.get_valid_dice()
            valid_roll_types = action.get_valid_roll_types()

            valid = (
                (valid_dice is None or self.NAME in valid_dice)
                and (valid_roll_types is None
                     or self.roll_type in valid_roll_types)
                and not action.is_restricted
            )
        return valid
