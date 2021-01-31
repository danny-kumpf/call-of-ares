from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.misc.Crown import Crown


class SearchStatue(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.player)
        self.hero = hero
        self.text = '%s: SEARCH STATUE' % self.hero.NAME

    def use(self, die):
        targets = self.master.board.get_valid_targets(
            TargetingInfo(self.hero.position,
                          [1],
                          self.target_validity,
                          linear=False,
                          los=True,
                          wrap=False)
        )
        tile, crown = self.ui.prompt_target(targets)
        if crown is None:
            # TODO
            self.ui.display_no_targets('SEARCH STATUE')
            result = -1
        else:
            roll, result = die.perform_roll('SEARCH_STATUE', crown.REQUIRED_ROLL)
            if result == 1:
                self.player.add_crown(crown)
                self.master.board.remove(tile, crown)

        return int(result)

    def get_valid_dice(self):
        return {'BLUE', 'PINK'}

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
