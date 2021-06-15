from call_of_ares.abstract.Altar import Altar
import os


class DrawTwoAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = ('Major Altar: Draw two dice')
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'major_altar.png'),
            os.path.join(self.GRAPHIC_DIR, 'draw_two_altar_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'draw_two_altar_used.png')
        )

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_altars else ''
        return ('%s%s\n'
                '\n'
                'Draw 2 dice.'
                % (self.NAME, used_str))

    def _use(self):
        dice = self.player.draw_dice(2)
        for die in dice:
            die.set_is_drawn(True)
        self.consume()
