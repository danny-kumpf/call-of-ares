from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.misc.DicePurchasing import UpgradeAction
from call_of_ares.misc.PopUpAction import PopUpAction


class RomanEngineering(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.NAME = 'ROMAN ENGINEERING'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.choices = []
        self.uses_this_turn = 0
        self.MAX_USES_PER_TURN = 2

    def get_description(self):
        return ('(%s) %s\n'
                'Used this turn: %i\n'
                '\n'
                'Subtract 2 from the die roll. Up to that many times, upgrade'
                ' any die. You may not use this power more than twice per turn.'
                % (self.hero.NAME, self.NAME, self.uses_this_turn))

    def _use(self, die):
        roll, unused = die.perform_roll(self.roll_type, allow_fail=False)
        n_upgrades = roll - 2
        consume_after = None
        result = 0
        n_upgraded = 0
        while n_upgraded < n_upgrades:
            valid_dice = self.player.get_valid_dice(self.dice_validity)
            if len(valid_dice) > 0:
                validated_input = self.ui.prompt_from_list(
                    valid_dice,
                    'Your dice (to UPGRADE)',
                    'Select a die to UPGRADE (%i/%i)' % (n_upgraded+1, n_upgrades),
                    cancel_effect='END'
                )
            else:
                validated_input = None
            if validated_input is None:  # timeout or... all pinks?
                break

            die_to_ug = valid_dice[validated_input]

            # Determine what we're upgrading into
            upgrade_actions = self.get_ug_actions(die_to_ug)
            if len(upgrade_actions) == 1:
                validated_input = 0
            elif len(upgrade_actions) > 1:
                choices = self.create_choices(upgrade_actions)
                validated_input = self.ui.prompt_from_list(
                    choices,
                    'Possible UPGRADES:',
                    '(%s): UPGRADE into...?' % self.NAME,
                    cancel_effect=None,
                    to_string=(lambda x: x.NAME)
                )
                if validated_input is None:
                    continue
            else:
                # Should never happen
                validated_input = None

            if validated_input is not None:
                # Perform the upgrade
                ug_to_use = upgrade_actions[validated_input]
                new_die = ug_to_use.upgrades_into(self.master)
                die_to_ug.copy_mods_onto(new_die)
                if new_die.is_being_used:
                    consume_after = new_die
                self.player.replace_die(die_to_ug, new_die)
                n_upgraded += 1
                result = 1
            else:
                break

        # only consider it a usage if we upgraded at least one die
        if result > 0:
            self.uses_this_turn += 1
            if self.uses_this_turn >= self.MAX_USES_PER_TURN:
                self.is_restricted = True

        # We have to do this here, since the new die is NOT within its use()
        # method, and therefore will not be naturally consumed
        if consume_after is not None:
            consume_after.consume(result)

        return result

    def get_ug_actions(self, die_to_ug):
        """
        Return the upgrade action(s) whose FROM field is this die
        :param die_to_ug:
        :return:
        """

        upgrade_actions = [a for a in self.player.purchase_actions
                           if (isinstance(a, UpgradeAction)
                               and a.FROM == die_to_ug.NAME)]
        return upgrade_actions

    def dice_validity(self, die):
        """
        Return whether this die can be upgraded. All non-pinks, but only if the
        relevant upgrade action is not restricted (handles greens and such)
        :param die:
        :return:
        """
        # ug_actions = self.get_ug_actions(die)  # this is empty for pinks
        # return False in [a.is_restricted for a in ug_actions]
        return die.NAME not in ['PINK']

    def create_choices(self, upgrade_actions):
        choices = []
        for a in upgrade_actions:
            choices.append(PopUpAction(self.player, a.INTO, master=self.master))
        return choices
