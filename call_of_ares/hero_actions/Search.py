from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.TargetingInfo import TargetingInfo


class Search(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.player)
        self.hero = hero
        self.text = '%s: Use this die to SEARCH' % self.hero.NAME

    def use(self, die):
        # TODO: implement for crowns
        target_info = TargetingInfo(self.hero.position, [0, 1], linear=False,
                                    los=True,
                                    target_type=Artifact)
        target = self.ui.prompt_target(target_info)
        if target is None:
            self.ui.display_no_targets('SEARCH')
            return -1

        roll, success = die.perform_roll('SEARCH', self.hero.BLUE)
        if success:
            self.player.add_artifact(self.master.board.entities[target])
            self.master.board.update(target, None)
        return int(success)

    def get_valid_dice(self):
        return {'BLUE', 'PINK'}
