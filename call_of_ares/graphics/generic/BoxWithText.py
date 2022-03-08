from call_of_ares.graphics.generic.OutlinedBox import OutlinedBox
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxWithText(OutlinedBox):
    """
    Outlined box that contains a single line of centered text. Text is auto-
    scaled to fit.
    """
    def __init__(self, size, color, text, text_sz, text_clr, border_w=4,
                 border_clr=gc.BLACK, game_obj=None):
        super().__init__(
            size,
            color,
            border_w=border_w,
            border_clr=border_clr
        )
        self.game_obj = game_obj

        # Constants
        self.TEXT_COLOR = text_clr  # white
        self.TEXT_HEIGHT = text_sz
        self.FONT = pygame.font.Font(None, self.TEXT_HEIGHT)

        self.text = text
        self.set_text(text)

    def set_text(self, text):
        self.base_image = self.get_empty_image()
        self.text = text
        text_surface = self.FONT.render("%s" % self.text,
                                        True,
                                        self.TEXT_COLOR,
                                        self.BOX_BKG_CLR).convert()
        inner_sz = (self.size[0] - 2 * self.BORDER_WIDTH - 2,
                    self.size[1] - 2 * self.BORDER_WIDTH - 2)
        text_rect = text_surface.get_rect()
        if text_rect[2] > inner_sz[0] or text_rect[3] > inner_sz[1]:
            # Scale the text down
            text_rect[2:] = self.scale_text(text_rect, inner_sz)
            text_surface = pygame.transform.scale(
                text_surface,
                text_rect[2:]
            )
        self.base_image.blit(
            text_surface,
            self.center_outer_inner(self.size, text_rect[2:])
        )
        self.blit(self.base_image, (0, 0))
        for p in self.parents:
            p.redraw_child(self)

    def scale_text(self, text_rect, target_sz):
        """
        Scale the graphic so that it fits into rect, without changing its aspect
        ratio, and center it in rect. Return the rect at whcih the graphic
        should be drawn relative to self.
        :param image:
        :param rect:
        :return:
        """
        scale = max(text_rect[2]/target_sz[0], text_rect[3]/target_sz[1])
        new_size = (int(text_rect[2]/scale), int(text_rect[3]/scale))
        return new_size

    def change_bg_color_to(self, clr):
        self.BOX_BKG_CLR = clr
        self.set_text(self.text)  # redraws and such
