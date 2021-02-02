from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.Altar import Altar


class SearchAltar(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.player)
        self.hero = hero
        self.text = '%s: SEARCH ALTAR' % self.hero.NAME

    def use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [1],
                                    self.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=False)
        tile, altar = self.master.get_target(target_info, cancel_effect=None)
        if altar is None:
            # User cancelled this search
            result = -1
        else:
            roll, result = die.perform_roll('SEARCH_ALTAR', altar.REQUIRED_ROLL)
            if result == 1:
                self.player.add_altar(altar)
                self.master.board.remove(tile, altar)

        return int(result)

    def get_valid_dice(self):
        return {'YELLOW', 'PINK'}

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
        altar = next((item for item in entities
                      if isinstance(item, Altar)), None)
        valid = altar is not None
        return valid, altar
