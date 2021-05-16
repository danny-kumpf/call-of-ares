from call_of_ares.graphics.OutlinedBox import OutlinedBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxWithText(OutlinedBox):
    """
    Outlined box that contains a single line of centered text
    """
    def __init__(self, grm, size, color, text, text_sz, text_clr, border_w=4,
                 border_clr=(0, 0, 0), game_obj=None):
        super().__init__(
            grm,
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
        self.image = self.get_empty_image()
        self.text = text
        text_surface = self.FONT.render("%s" % self.text,
                                        True,
                                        self.TEXT_COLOR,
                                        self.BOX_BKG_CLR).convert()
        self.image.blit(
            text_surface,
            self.center_outer_inner(self.size, text_surface.get_rect()[2:])
        )
        if self.parent is not None:
            self.parent.redraw_child(self)

