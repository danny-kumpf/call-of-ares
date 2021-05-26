from call_of_ares.graphics.BoxWithImage import BoxWithImage
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BlessingGraphic(BoxWithImage):
    def __init__(self, grm, size, img_path, border_w=4, border_clr=(0, 0, 0),
                 game_obj=None, color=(255, 255, 255)):
        super().__init__(
            grm,
            size,
            img_path,
            border_w=border_w,
            border_clr=border_clr,
            game_obj=game_obj,
            color=color)
        self.used_image = self.construct_used_image()
        self.unused_image = self.base_image.copy()

    def construct_used_image(self):
        """
        The blessing "used" image is just a grayed-out version
        :return:
        """
        used_image = self.base_image.copy()
        gray_layer = pygame.Surface((self.size[0] - 2 * self.BORDER_WIDTH,
                                    self.size[1] - 2 * self.BORDER_WIDTH))
        gray_layer.set_alpha(200)
        gray_layer.fill((150, 150, 150))
        used_image.blit(gray_layer, (self.BORDER_WIDTH, self.BORDER_WIDTH))
        return used_image

    def switch_to_used(self):
        self.blit(self.used_image, (0, 0))
        for p in self.parents:
            p.redraw_child(self)

    def switch_to_unused(self):
        self.blit(self.unused_image, (0, 0))
        for p in self.parents:
            p.redraw_child(self)