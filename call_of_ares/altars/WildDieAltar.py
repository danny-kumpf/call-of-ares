from call_of_ares.abstract.Altar import Altar
import os


class WildDieAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = 'Major Altar: Use any die for any action'
        self.PHASE = 'DICE_ACTION'
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.sprite_path = os.path.join(
            'dist', 'graphics', 'board_objects', 'major_altar.png')
        self.link_graphic()

    def use(self, die):
        action = self.master.get_action(self.player,
                                        self.action_validity,
                                        cancel_effect=None)
        if action is None:
            result = -1
        else:
            result = action.use(die)
            if result >= 0:
                self.consume()
        return result

    def get_valid_dice(self):
        return {'WHITE', 'BLUE', 'RED', 'YELLOW', 'GREEN'}

    def action_validity(self, action):
        return hasattr(action, 'hero') and not action.is_restricted

