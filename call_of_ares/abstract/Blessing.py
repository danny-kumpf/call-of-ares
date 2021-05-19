from call_of_ares.abstract.Consumable import Consumable
from call_of_ares.graphics.BoxWithImage import BoxWithImage
import os


class Blessing(Consumable):

    def __init__(self, master):
        super().__init__(None, master=master)
        self.PURCHASER = False
        self.NAME = 'BLESSING'

    def _use(self, *args):
        pass

    def consume(self):
        self.player.blessings.remove(self)
        self.player.used_blessings.append(self)

    def link_graphic(self, file_name):
        sprite_path = os.path.join(
            'graphics', 'consumables', file_name)
        self.graphic = BoxWithImage(
            self.master.grm,
            (65, 65),
            sprite_path,
            game_obj=self)