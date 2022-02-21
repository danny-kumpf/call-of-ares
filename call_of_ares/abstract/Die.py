from call_of_ares.abstract.Consumable import Consumable
from call_of_ares.graphics.DieGraphic import DieGraphic
import random
import copy


class Die(Consumable):
    def __init__(self, master):
        super().__init__(None, master)
        self.PHASE = 'PLAYER_ACTION'
        self.value = None
        self.text = None

        # Subclasses implement these
        self.NAME = None
        self.PURCHASE_COST = None
        self.MONEY = None
        self.modifier = 0
        self.roll_type = None
        self.consume_result = None
        self.is_drawn = False
        self.spend_for = None
        self.BASE_VALID_ROLL_TYPES = None
        self.this_roll_valid_types = None
        self.is_being_used = False
        self.upgrades = []
        self.temp_roll_type_restriction = {}
        self.graphic = None
        self.is_set = False
        self.BASE_MODIFIER = 0

    def get_description(self):
        valid_roll_types = self.get_valid_roll_types()
        uses_str = ('Any action' if len(valid_roll_types) == 7
                    else ', '.join(valid_roll_types))
        mod_sign = '+' if self.modifier > 0 else ''
        mod_str = ('\nModifier: %s%i' % (mod_sign, self.modifier)
                   if (not self.modifier == self.BASE_MODIFIER
                       or not self.modifier == 0)
                   else '')
        asterisks = (' (*)' if (hasattr(self, 'temp_dice_action_restriction'))
                     else '')
        return ('%s Die%s\n'
                '\n'
                'Uses:\n'
                '%s\n'
                '\n'
                'Income: $%i\n'
                '%s'
                % (self.NAME, asterisks, uses_str, self.MONEY, mod_str))

    def link_graphic(self):
        self.graphic = DieGraphic(self)

    def _use(self, roll_types=None, use_for=None):
        """

        :param roll_types: (list of str)
            What roll types we can use the die for. The player will be prompted.
            MOVE, ATTACK, SEARCH_ARTIFACT, SEARCH_CROWN, MINOR_POWER,
            SEARCH_ALTAR, or MAJOR_POWER. Only use this arg for transmuters.
        :param use_for:
            An Action object. The die will be used for this action. roll_types
            is not used if this arg is not None.
        :return:
        """
        self.is_being_used = True

        if use_for is None:
            if roll_types is None:
                self.this_roll_valid_types = self.get_valid_roll_types()
            else:
                self.this_roll_valid_types = roll_types

            use_for = self.master.get_action(self.player,
                                             self.dice_action_validity)
            self.this_roll_valid_types = None  # reset this; not really necessary

        result = -1
        if use_for is not None:  # selected action COULD be None
            result = use_for.use(self)
            if result >= 0:
                self.consume(result)

        self.is_being_used = False
        return result

    def consume(self, result):
        """
        What happens to dice right after they are used?
        :return:
        """
        if self.consume_result is not None:
            self._consume(self.consume_result)
            self.consume_result = None
        else:
            self._consume(result)

    def _consume(self, result):
        """
        The only way dice should EVER move into the spent pool is by consume(-1).
        This guarantees that the die is fully reset.
        :param result:
        :return:
        """
        # If this die isn't in any of the player's pools, then it's slated
        # for garbage collection and we can just do nothing.
        if self in self.player.get_valid_dice(lambda x: True):
            self.is_set = False
            self.set_value(None)
            self.modifier = self.BASE_MODIFIER

            # If we were given a temporary dice action restriction function
            # (which  only the Celt does right now), clear it.
            if hasattr(self, 'temp_dice_action_restriction'):
                del self.temp_dice_action_restriction
            self.temp_roll_type_restriction = {}  # only CELT does this too

            if result in [0, 1]:  # succes
                mv_to = 'USED'
            elif result == -1:
                # When we consume for -1, we're going into spent pool. We can
                # only remove "spend_for" and "drawn" modifications here
                self.set_is_drawn(False)
                self.spend_for = None
                mv_to = 'SPENT'
            self.player.move_die_to(self, mv_to)

    def perform_roll(self, roll_type, required_roll=None, allow_fail=None,
                     allow_mods=None, is_hit=True):
        """
        1. Roll this die (or just use its set value)
        2. Allow the user to fail (for non-thresholded rolls)
        3. If fail, prompt any FAILED_ROLL actions
        :return (value, bool):
            The final die value and whether the roll was successful
        """
        self.roll_type = roll_type
        self.get_value()
        if required_roll is None:
            # No required roll, so this is non-thresholded (ie cant fail)
            allow_fail = False if allow_fail is None else allow_fail
            allow_mods = True if allow_mods is None else allow_mods
            success = self.determine_non_thresholded_result(allow_fail,
                                                            allow_mods)
        else:
            # Has required roll, so this is thresholded (ie can fail)
            allow_fail = False if allow_fail is None else allow_fail
            allow_mods = False if allow_mods is None else allow_mods
            success = self.determine_thresholded_result(required_roll,
                                                        allow_fail,
                                                        allow_mods,
                                                        is_hit)
        roll = min(6, self.value + self.modifier)
        self.is_set = False    # Sets only stay for a SINGLE roll
        self.roll_type = None  # this is only set during a roll

        # Only after all the recursive calls are done, add an increment
        self.master.timer.add_increment()

        return roll, success

    def determine_thresholded_result(self, required_roll, allow_fail, allow_mods,
                                     is_hit=True):
        """
        Determine if this current die's value is high enough for a successful
        roll. Allow the user to use FAILED_ROLL actions if it's not. Return
        the result once the user is satisfied, one way or the other.
        :return:
        """
        # Thresholded roll
        success = self.value + self.modifier >= required_roll

        # Allow the user to modify their roll, if applicable
        validated_input = None
        if not success:
            validated_input = self.allow_dice_modification(required_roll,
                                                           success,
                                                           allow_fail=False,
                                                           allow_mods=True,
                                                           is_hit=is_hit)
        elif allow_fail or allow_mods:
            # Successful, but we are allowing a choice (eg friendly fire)
            validated_input = self.allow_dice_modification(required_roll,
                                                           success,
                                                           allow_fail,
                                                           allow_mods,
                                                           is_hit)
        else:
            self.ui.display_roll(self, required_roll, success, is_hit)

        if validated_input is not None:
            if validated_input not in [0, 1]:
                # This means we used an action
                success = self.determine_thresholded_result(required_roll,
                                                            allow_fail,
                                                            allow_mods,
                                                            is_hit)
            else:
                # 1 means accept, so keep the old value. 0 is fail.
                success = False if validated_input == 0 else success

        return success

    def determine_non_thresholded_result(self, allow_fail, allow_mods):
        """
        Allow the user to accept their roll, fail the die, or use FAILED_ROLL
        actions. Return the result once the user is satisfied.
        :return:
        """
        # Non-thresholded roll
        if self.value + self.modifier >= 6:
            allow_mods = False
        validated_input = self.allow_dice_modification(allow_fail=allow_fail,
                                                       allow_mods=allow_mods)

        if validated_input not in [0, 1]:
            success = self.determine_non_thresholded_result(allow_fail,
                                                            allow_mods)
        else:
            success = validated_input
        return success

    def allow_dice_modification(self, required=None, success=None,
                                allow_fail=False, allow_mods=False, is_hit=True):
        """
        Call this method when a die roll fails. It prompts the user for any
        FAILED_ROLL actions. Modifies self.value
        :return: (bool)
            Whether or not the player used an action on this failed roll.
        """

        if allow_mods:
            fail_actions = self.player.get_valid_actions(
                self.failed_roll_action_validity)
        else:
            fail_actions = []

        validated_input = self.ui.prompt_dice_modification(
            self, required, success, fail_actions, allow_fail, is_hit=is_hit,
            cancel_effect='FORCE')

        if validated_input is None:  # timeout or no options; just accept the die
            validated_input = 1
            
        if validated_input not in [0, 1]:  # 0 and 1 for raw fail and accept
            fail_actions[validated_input - 2].use(self)
        return validated_input

    def set_value(self, value):
        """
        Set the value on the die, and update various displays. This is called
        ANY time the value on the die changes, not just for "set die" actions
        :param value:
        :return:
        """
        self.value = value
        self.set_text()
        self.ui.display_die_value(self)

    def set(self, value):
        """
        Officially "set" this die such that the next roll will have this value
        :return:
        """
        self.is_set = True
        self.set_value(value)

    def get_value(self):
        if not self.is_set:
            self.roll()

    def roll(self):
        self.set_value(random.randint(1, 6))

    def set_is_drawn(self, is_drawn):
        self.is_drawn = is_drawn
        self.set_text()

    def set_text(self):
        mod_str = '' if self.modifier == 0 else ' + %i' % self.modifier
        val_str = ('' if self.value is None
                   else ' (Value = %i%s)' % (self.value, mod_str))
        drawn_str = '' if not self.is_drawn else ' (DRAWN)'
        self.text = '%s Die%s%s' % (self.NAME, drawn_str, val_str)

    def copy_mods_onto(self, other):
        """
        Copy all mutable parameters of this die onto other
        :param other:
        :return:
        """
        other.consume_result = self.consume_result
        other.set_is_drawn(self.is_drawn)
        other.set_value(self.value)
        other.spend_for = self.spend_for
        other.is_being_used = self.is_being_used
        other.modifier = (other.BASE_MODIFIER
                          + (self.modifier - self.BASE_MODIFIER))

    def get_valid_roll_types(self):
        roll_types = copy.copy(self.BASE_VALID_ROLL_TYPES)
        if (self.player is not None
            and (not self.player.used_wild_move and 'MOVE' not in roll_types)
        ):
            roll_types.append('MOVE')
        for item in self.temp_roll_type_restriction:
            if item in roll_types:
                roll_types.remove(item)
        return roll_types

    def dice_action_validity(self, action):
        """
        What kind of actions can this die be used for?
        :param action:
        :return:
        """
        if hasattr(self, 'temp_dice_action_restriction'):
            is_special_restricted = self.temp_dice_action_restriction(action)
        else:
            is_special_restricted = False

        return (action.PHASE == 'DICE_ACTION'
                and action.roll_type in self.this_roll_valid_types
                and not action.is_restricted
                and not is_special_restricted)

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
