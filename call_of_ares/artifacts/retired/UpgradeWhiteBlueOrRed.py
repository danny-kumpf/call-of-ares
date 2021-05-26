from call_of_ares.abstract.Artifact import Artifact
import copy


class UpgradeWhiteBlueOrRed(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = ('Artifact: Upgrade a WHITE, BLUE, or RED die from your'
                     ' Ready Pool, Purchase Pool, or Spent Pool')
        self.PHASE = 'PLAYER_ACTION'

    def _use(self):
        dice = self.player.get_valid_dice(self.validity_fn)
        upgrade_actions = []
        for die in dice:
            for ug in die.upgrades:
                if self.upgrade_validity(ug):
                    upgrade_actions.append(ug)

        if len(upgrade_actions) == 0:
            upgrade = None
        else:
            validated_input = self.ui.prompt_upgrade(upgrade_actions,
                                                     cancel_effect=None,
                                                     apply_cost=False)
            upgrade = (None if validated_input is None
                       else upgrade_actions[validated_input])

        result = -1
        if upgrade is not None:
            upgrade.use(apply_cost=False)
            result = 1
            self.consume()

        return result

    def validity_fn(self, die):
        return (
                (die in self.player.ready_pool
                 or die in self.player.purchase_pool
                 or die in self.player.spent_pool)
                and die.NAME in {'RED', 'WHITE', 'BLUE'}
        )

    def upgrade_validity(self, upgrade):
        return not upgrade.is_restricted


# From UserInterface:
def prompt_in_place_upgrade(self, dice, player, cancel_effect=None):
    """
    Separate prompt for this guy, because we need to know where the die
    comes from. Sigh, lol.
    """
    # DEPRECATED function? Only used in old upgrade artifact? But we could
    # Make a new major altar that does this, probably

    self.active_prompt_list = dice
    print('\nAvailable Dice (Ready Pool):')
    for idx, die in enumerate(dice):
        if die in player.ready_pool:
            print('    %i: %s' % (idx, die.text))
    print('Available Dice (Purchase Pool):')
    for idx, die in enumerate(dice):
        if die in player.purchase_pool:
            print('    %i: %s' % (idx, die.text))
    raw_input = self.get_raw_input('Select a die to upgrade >> ')
    validated_input = self.validate_response(
        raw_input,
        range(len(dice)),
        cancel_effect,
        self.prompt_in_place_upgrade,
        *[dice, player, cancel_effect]
    )
    return validated_input