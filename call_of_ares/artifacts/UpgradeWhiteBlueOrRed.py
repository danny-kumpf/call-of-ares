from call_of_ares.abstract.Artifact import Artifact
import copy


class UpgradeWhiteBlueOrRed(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = ('Artifact: Upgrade a WHITE, BLUE, or RED die from your'
                     ' Ready Pool, Purchase Pool, or Spent Pool')
        self.PHASE = 'PLAYER_ACTION'

    def use(self):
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
