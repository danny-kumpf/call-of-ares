from call_of_ares.graphics.Graphical import Graphical
import call_of_ares.graphics.conversions as conv
import copy
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoardObjectGraphic(Graphical):
    def __init__(self, game_obj, img_path, unused_img_path=None,
                 used_image_path=None):
        super().__init__(size=(65, 65))
        self.grm = game_obj.master.grm
        self.master = game_obj.master
        self.game_obj = game_obj

        self.base_image = pygame.image.load(img_path).convert_alpha()
        if unused_img_path is not None:
            self.unused_image = pygame.image.load(unused_img_path).convert_alpha()
        else:
            self.unused_image = None
        if used_image_path is not None:
            self.used_image = pygame.image.load(used_image_path).convert_alpha()
        else:
            self.used_image = None

        #self.blit(loaded, (0, 0))
        if self.base_image.get_alpha():
            self.base_image = self.base_image.convert_alpha()
            # self.base_image = self.image.convert_alpha()
        else:
            self.base_image = self.base_image.convert()
            self.base_image.set_colorkey((255, 0, 255))
            # self.base_image = self.image.convert()
            # self.base_image.set_colorkey((255, 0, 255))

        self.size = self.base_image.get_rect()[2:]  # should match above
        self.image = self.base_image.copy()

    def highlight(self, color=None, **kwargs):
        if self.game_obj.position is None:
            super().highlight(color, **kwargs)
        else:
            self.grm.board.highlight_at('targets', self.game_obj.position)
            self.grm.board.redraw()

    def un_highlight(self):
        if self.game_obj.position is None:
            super().un_highlight()
        else:
            self.grm.board.clear_targets()
            self.grm.board.redraw()

    def switch_to_unused(self):
        #self.base_image = self.unused_image.copy()
        self.blit(self.unused_image, (0, 0))  # modifies base image
        for p in self.parents:
            p.redraw_child(self)

    def switch_to_used(self):
        self.blit(self.used_image, (0, 0))  # modifies base image
        for p in self.parents:
            p.redraw_child(self)