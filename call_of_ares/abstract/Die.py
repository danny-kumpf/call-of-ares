from call_of_ares.abstract.Consumable import Consumable
import random
import types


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
        if not hasattr(self.player, 'temp_dice_action_validity'):
            validity_fn = self.dice_action_validity
        else:
            # This bit is for the Celt only, so far.
            # Link the player's temporary function to this object
            self.temp_dice_action_validity = types.MethodType(
                self.player.temp_dice_action_validity, self)
            validity_fn = self.temp_dice_action_validity

        action = self.master.get_action(self.player, validity_fn)
        if action is not None:
            result = action.use(self)
            if result >= 0:
                self.consume(result)

    def consume(self, result):
        """
        What happens to dice right after they are used?
        :return:
        """

        # Delete any temporary validity functions when the die is consumed.
        if hasattr(self, 'temp_dice_action_validity'):
            del self.temp_dice_action_validity

        # Consume the die using a temp function, if necessary, or the default
        if not hasattr(self, 'temp_consume'):
            self._consume(result)
        else:
            # Celt and Viking provide temporary consume methods.
            self.temp_consume(result)
            del self.temp_consume

    def _consume(self, result):
        self.set_value(None)
        self.player.ready_pool.remove(self)
        if result == 1:
            self.player.purchase_pool_success.append(self)
        elif result == 0:
            self.player.purchase_pool_fail.append(self)
        elif result == -1:
            self.player.spent_pool.append(self)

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
        success = self.determine_roll_result(required_roll, roll_type)

        while not success:
            action_was_used = self.on_fail()  # modifies self.value if action used
            if action_was_used:
                success = self.determine_roll_result(required_roll, roll_type)
            else:
                break

        roll = self.value + self.modifier
        self.set_value(None)  # Sets only stay for a SINGLE roll
        self.roll_type = None  # this is only set during a roll

        return roll, success

    def determine_roll_result(self, required_roll, roll_type):
        """
        Determine if this current die's value is high enough for a successful
        roll. Allow the user to use FAILED_ROLL actions if it's not. Return
        the result once the user is satisfied, one way or the other.
        :param required_roll:
        :param roll_type:
        :return:
        """
        if required_roll > 0:
            success = self.value + self.modifier >= required_roll
        else:
            success = self.ui.prompt_non_thresholded_roll(
                self, roll_type, cancel_effect='FAIL')
            if success is None:
                success = 0
        self.ui.display_roll(self, roll_type, required_roll, success)
        return success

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
