from call_of_ares.abstract.Consumable import Consumable
from call_of_ares.graphics.BoardObjectGraphic import BoardObjectGraphic
import os


class Altar(Consumable):

    def __init__(self, master, tile):
        super().__init__(None, master=master)
        self.NAME = None
        self.text = None
        self.PHASE = None
        self.graphic = None
        self.is_hidden = True
        self.position = tile
        self.GRAPHIC_DIR = os.path.join('graphics', 'board_objects')

    def _use(self, *args):
        # Subclasses must implement
        pass

    def consume(self):
        self.player.altars.remove(self)
        self.player.used_altars.append(self)
        self.is_hidden = False
        self.ui.display_consume(self)
        self.master.timer.add_increment()

    def link_graphic(self, board_path, unused_path, used_path):
        self.graphic = BoardObjectGraphic(
            self, board_path, unused_path, used_path)
