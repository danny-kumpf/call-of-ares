from call_of_ares.abstract.Consumable import Consumable
from call_of_ares.graphics.BoardObjectGraphic import BoardObjectGraphic


class Altar(Consumable):

    def __init__(self, master, tile):
        super().__init__(None, master=master)
        self.NAME = None
        self.text = None
        self.PHASE = None
        self.sprite_path = None
        self.graphic = None
        self.position = tile

    def _use(self, *args):
        # Subclasses must implement
        pass

    def consume(self):
        self.player.altars.remove(self)
        self.player.used_altars.append(self)
        self.is_hidden = False
        self.ui.display_consume(self)

    def link_graphic(self):
        self.graphic = BoardObjectGraphic(self, self.sprite_path)
