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
        self.sprite_path = os.path.join(
            'dist', 'graphics', 'board_objects', 'major_altar.png')
        self.link_graphic()

    def use(self):
        self.player.draw_dice(2)
        self.consume()
