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
        validated_input = self.ui.prompt_in_place_upgrade(dice,
                                                          self.player,
                                                          cancel_effect=None)
        result = -1
        if validated_input is not None:
            die_to_upgrade = dice[validated_input]
            new_die = copy.copy(self.master.upgrades[die_to_upgrade.NAME])
            die_to_upgrade.copy_mods_onto(new_die)
            self.player.replace_die(die_to_upgrade, new_die)
            result = 1
            self.consume()
        return result

    def validity_fn(self, die):
        return (
                (die in self.player.ready_pool
                 or die in self.player.purchase_pool_fail
                 or die in self.player.purchase_pool_success
                 or die in self.player.purchase_pool_zero
                 or die in self.player.spent_pool)
                and die.NAME in self.master.upgrades
                and die.NAME in {'RED', 'WHITE', 'BLUE'}
        )
