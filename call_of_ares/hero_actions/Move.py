from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.misc.TargetingInfo import TargetingInfo
import call_of_ares.abstract.Hero as Hero


class Move(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.master)
        self.NAME = 'MOVE'
        self.hero = hero
        self.text = '%s: MOVE' % self.hero.NAME
        self.roll_type = 'MOVE'

    def get_description(self):
        return ('(%s) %s\n'
                '\n'
                'MOVE the %s up to the number of tiles indicated for this roll'
                ' value.'
                % (self.hero.NAME, self.NAME, self.hero.NAME))

    def _use(self, die=None, max_move=None, cancel_effect='FAIL'):
        """
        :param die: Die to use for movement. None if max_move is supplied
        :param max_move: Number of squares to move. None if die is supplied
        :return:
        """
        if die is not None:
            if die.NAME != 'WHITE':
                validated_input = self.ui.prompt_confirm_permanent_effect(self)
                if validated_input != 1:
                    # User cancelled
                    return -1

            roll, success = die.perform_roll(self.roll_type)
            max_move = self.hero.MOVES[min(roll, 6) - 1]
            if success == 0:
                return 0  # fail immediately and return

        move_range = range(0, max_move + 1)
        target_info = TargetingInfo(self.hero.position,
                                    move_range,
                                    self.target_validity,
                                    linear=False,
                                    los=False,
                                    wrap=True,
                                    hero=self.hero)
        self.ui.display_move_selection(self.hero, max_move)
        destination, unused = self.master.get_target(target_info,
                                                     cancel_effect)
        if destination is None:
            # User cancelled after rolling, which fails the die
            result = 0
        else:
            origin = self.hero.position
            self.hero.position = destination
            self.hero.moved_this_turn = True
            self.master.board.remove(origin, self.hero)
            self.master.board.add(destination, self.hero)
            self.ui.display_move(self.hero, origin, destination)
            if (
                die is not None
                and self.roll_type not in die.BASE_VALID_ROLL_TYPES
                and self.roll_type in die.get_valid_roll_types()
            ):
                self.player.used_wild_move = True
            result = 1
        return result

    def target_validity(self, entities):
        """
        This function gets called on each board tile's contents to determine
        whether that tile is a valid target for this action.
        :param entities:
            board.entities[tile] for some tile
        :return:
            bool (tile has valid target)
            obstruction (a hero, if such a thing exists, or None)
        """
        obstruction = None
        for item in entities:
            if isinstance(item, Hero.Hero):
                obstruction = item
            elif isinstance(item, str) and self.hero.player.color not in item:
                # If the item is a str, it's either <color>_START_ZONE or STATUE
                obstruction = item

        valid = obstruction is None
        return valid, obstruction

    # def link_graphic(self):
    #     self.graphic = self.hero.hero_card_graphic.move
    #     self.graphic.game_obj = self
