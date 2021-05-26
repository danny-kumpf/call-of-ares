from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower


class SwiftSearch(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'SWIFT SEARCH'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def _use(self, die):
        """
        Move this hero up to three spaces. You may pick up an adjacent artifact
        during movement.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type, self.required_roll)
        if result:
            # Move 3, hit one hero on the way

            has_hit = False
            for i in range(3):
                self.ui.display_swift_search(i, has_hit)
                this_res = self.hero.move.use(max_move=1, cancel_effect='END')
                if this_res == 0:
                    # User cancelled the move. Attack is finished.
                    break
                if not has_hit:
                    target_info = TargetingInfo(
                        self.hero.position,
                        [0, 1],
                        self.hero.search_artifact.target_validity,
                        linear=True,
                        los=True,
                        wrap=False)
                    self.ui.display_artifact_to_collect()
                    tile, target = self.master.get_target(target_info,
                                                          cancel_effect=None)
                    if target is not None:
                        self.player.add_artifact(target)
                        has_hit = True

        return result
