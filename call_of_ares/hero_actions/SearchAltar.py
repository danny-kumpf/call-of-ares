from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.Altar import Altar
import call_of_ares.abstract.Hero as Hero


class SearchAltar(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.master)
        self.hero = hero
        self.text = '%s: SEARCH ALTAR' % self.hero.NAME
        self.roll_type = 'SEARCH_ALTAR'
        self.NAME = 'SEARCH ALTAR'

    def _use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [0, 1],
                                    self.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=False)
        tile, altar = self.master.get_target(target_info, cancel_effect=None)
        if altar is None:
            # User cancelled this search
            result = -1
        else:
            roll, result = die.perform_roll(self.roll_type,
                                            altar.REQUIRED_ROLL,
                                            is_hit=False)
            if result == 1:
                self.player.add_altar(altar)

        return int(result)

    def target_validity(self, entities):
        """
        This function gets called on each board tile's contents to determine
        whether that tile is a valid target for this action.
        :param entities:
            board.entities[tile] for some tile
        :return:
            bool (tile has valid target)
            Altar (an altar, if such a thing exists, or None)
        """
        altar = None
        valid = False

        for item in entities:
            if isinstance(item, Altar):
                altar = item
                valid = True
            elif isinstance(item, Hero.Hero) and item not in self.player.heroes:
                return False, None
        return valid, altar

    def transform(self):
        target_info = TargetingInfo(self.hero.position,
                                    [0, 1],
                                    self.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=False)
        targets = self.master.board.get_valid_targets(target_info)
        target_objs = [t[1] for t in targets]
        return target_objs