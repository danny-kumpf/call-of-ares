from call_of_ares.abstract.Altar import Altar
import os
from call_of_ares.misc.PopUpAction import PopUpAction
from call_of_ares.misc.DicePurchasing import UpgradeAction


class UpgradeAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.N_UPGRADES = 2
        self.text = 'Major Altar: Up to %i times, upgrade any die' % self.N_UPGRADES
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'major_altar.png'),
            os.path.join(self.GRAPHIC_DIR, 'upgrade_altar_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'upgrade_altar_used.png')
        )

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_altars else ''
        return ('%s%s\n'
                '\n'
                'Up to %i times, upgrade any die (Victory Token restriction'
                ' for YELLOW to GREEN upgrade still applies).'
                % (self.NAME, used_str, self.N_UPGRADES))

    def _use(self):
        n_upgraded = 0
        while n_upgraded < self.N_UPGRADES:
            valid_dice = self.player.get_valid_dice(self.dice_validity)
            if len(valid_dice) > 0:
                cancel_effect = 'END' if n_upgraded > 0 else None
                validated_input = self.ui.prompt_from_list(
                    valid_dice,
                    'Your dice (to UPGRADE)',
                    'Select a die to UPGRADE (%i/%i)' % (n_upgraded+1, self.N_UPGRADES),
                    cancel_effect=cancel_effect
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
                self.player.replace_die(die_to_ug, new_die)  # deletes old die
                n_upgraded += 1
            else:
                break

        result = -1 if n_upgraded == 0 else 1
        if n_upgraded > 0:
            self.consume()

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
        ug_actions = self.get_ug_actions(die)  # this is empty for pinks
        return False in [a.is_restricted for a in ug_actions]

    def create_choices(self, upgrade_actions):
        choices = []
        for a in upgrade_actions:
            choices.append(PopUpAction(self.player, a.INTO, master=self.master))
        return choices