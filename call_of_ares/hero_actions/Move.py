from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.Hero import Hero


class Move(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.player)
        self.hero = hero
        self.text = '%s: MOVE' % self.hero.NAME
        self.wild_move = {'BLUE', 'RED', 'YELLOW', 'GREEN'}

    def use(self, die=None, max_move=None):
        """
        :param die: Die to use for movement. None if max_move is supplied
        :param max_move: Number of squares to move. None if die is supplied
        :return:
        """
        if die is not None:
            roll, success = die.perform_roll('MOVE')  # TODO: handle failing
            max_move = self.hero.MOVES[roll-1]
            if success == 0:
                return 0

        move_range = range(0, max_move + 1)
        targets = self.master.board.get_valid_targets(
            TargetingInfo(self.hero.position,
                          move_range,
                          self.target_validity,
                          linear=False,
                          los=False,
                          wrap=True)
        )
        destination, unused = self.ui.prompt_target(targets)
        # TODO: Distinguish between player cancel and no targets
        if destination is None:
            self.ui.display_no_targets('MOVE')
            result = -1
        else:
            origin = self.hero.position
            self.hero.position = destination

            self.master.board.remove(origin, self.hero)
            self.master.board.add(destination, self.hero)
            self.ui.display_move(self.hero, origin, destination)
            if die is not None and die.NAME in self.wild_move:
                self.player.used_wild_move = True
            result = 1

        return result

    def get_valid_dice(self):
        valid = {'WHITE', 'PINK'}
        if not self.player.used_wild_move:
            valid.update(self.wild_move)
        return valid

    def target_validity(self, entities):
        """
        This function gets called on each board tile's contents to determine
        whether that tile is a valid target for this action.
        :param entities:
            board.entities[tile] for some tile
        :return:
            bool (tile has valid target)
            Hero (a hero, if such a thing exists, or None)
        """
        print(entities)
        hero = next((item for item in entities
                     if isinstance(item, Hero)), None)
        valid = hero is None
        return valid, hero
