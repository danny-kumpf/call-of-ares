from call_of_ares.graphics.generic.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class OutlinedBox(Graphical):
    """
    Colored box with an outline.
    """
    def __init__(self, size, color, border_w=3, border_clr=(0, 0, 0),
                 game_obj=None, invisible=False):
        """

        :param grm:
        :param size:
        :param color:
        :param border_w:
            Border width in pixels, on each edge.
        :param border_clr:
        """
        super().__init__(size)
        self.game_obj = game_obj
        self.invisible = invisible

        # Constant
        self.BOX_BKG_CLR = color   # light gray
        self.BORDER_CLR = border_clr  # black
        self.BORDER_WIDTH = border_w

        self.base_image = self.get_empty_image()
        self.image.blit(self.base_image, (0, 0))

    def get_empty_image(self):
        img = pygame.Surface(self.size).convert_alpha()
        if self.invisible:
            img.fill((0, 0, 0, 0))
        else:
            img.fill(self.BOX_BKG_CLR)
            pygame.draw.rect(
                img,
                self.BORDER_CLR,
                (0, 0, self.size[0], self.size[1]),
                self.BORDER_WIDTH*2-1
            )
        return img

    # def change_bg_color_to(self, clr):
    #     self.BOX_BKG_CLR = clr
    #     self.base_image = self.get_empty_image()
    #     self.image.blit(self.base_image, (0, 0))
    #     for p in self.parents:
    #         p.redraw_child(self)
