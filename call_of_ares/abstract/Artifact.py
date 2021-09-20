from call_of_ares.abstract.Consumable import Consumable
from call_of_ares.graphics.BoardObjectGraphic import BoardObjectGraphic
import os


class Artifact(Consumable):

    def __init__(self, master):
        super().__init__(None, master=master)
        self.NAME = 'ARTIFACT'
        self.text = None
        self.PHASE = None
        self.graphic = None
        self.position = None
        self.GRAPHIC_DIR = os.path.join('graphics', 'board_objects')
        self.is_hidden = True

    def _use(self, *args):
        # Subclasses must implement
        pass

    def consume(self):
        # this if... because of viking? not sure
        if self in self.player.artifacts and self not in self.player.used_artifacts:
            self.player.artifacts.remove(self)
            self.player.used_artifacts.append(self)
            self.is_hidden = False
            self.ui.display_consume(self)
        self.master.timer.add_increment()

    def link_graphic(self, unused_img_path, used_img_path):
        sprite_path = os.path.join(self.GRAPHIC_DIR, 'artifact.png')
        self.graphic = BoardObjectGraphic(
            self, sprite_path, unused_img_path, used_img_path)
