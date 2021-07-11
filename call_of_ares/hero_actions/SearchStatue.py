from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.misc.Crown import Crown


class SearchStatue(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.master)
        self.hero = hero
        self.text = '%s: SEARCH CROWN' % self.hero.NAME
        self.roll_type = 'SEARCH_CROWN'
        self.NAME = 'SEARCH CROWN'

    def _use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [1],
                                    self.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=False)
        tile, crown = self.master.get_target(target_info, cancel_effect=None)
        if crown is None:
            # User cancelled this search
            result = -1
        else:
            roll, result = die.perform_roll(self.roll_type,
                                            crown.REQUIRED_ROLL,
                                            is_hit=False)
            if result == 1:
                self.player.add_crown(crown)

        return result

    def target_validity(self, entities):
        """
        This function gets called on each board tile's contents to determine
        whether that tile is a valid target for this action.
        :param entities:
            board.entities[tile] for some tile
        :return:
            bool (tile has valid target)
            Crown (a crown, if such a thing exists, or None)
        """
        crown = next((item for item in entities
                      if (isinstance(item, Crown)
                          and item.player is self.player)), None)
        valid = crown is not None
        return valid, crown

    def transform(self):
        target_info = TargetingInfo(self.hero.position,
                                    [1],
                                    self.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=False)
        targets = self.master.board.get_valid_targets(target_info)
        target_objs = [t[1] for t in targets]
        return target_objs
