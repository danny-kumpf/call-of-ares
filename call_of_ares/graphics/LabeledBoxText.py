from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.BoxContainer import BoxContainer
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LabeledBoxText(Graphical):
    """
    Combination of a BoxWithText (representing the box header) and another
    BoxWithText (representing the contents of the main box)
    """
    def __init__(self, grm, size, header_text, header_text_sz, header_text_clr,
                 header_clr, box_text, box_text_sz, box_text_clr,
                 box_clr, border_w, border_clr, game_obj=None):
        super().__init__(grm, size)

        self.game_obj = game_obj
        if game_obj is not None:
            game_obj.graphic = self

        header_rect = pygame.Rect(0,
                                  0,
                                  self.size[0],
                                  header_text_sz + 5)
        header = BoxWithText(grm,
                             header_rect[2:],
                             header_clr,
                             header_text,
                             header_text_sz,
                             header_text_clr,
                             border_w=border_w,
                             border_clr=border_clr)
        self.add_child('header', header, header_rect)

        box_rect = pygame.Rect(0,
                               header_rect[3] - border_w,
                               self.size[0],
                               self.size[1] - (header_rect[3] - border_w))
        box = BoxWithText(grm,
                          box_rect[2:],
                          box_clr,
                          box_text,
                          box_text_sz,
                          box_text_clr,
                          border_w=border_w,
                          border_clr=border_clr)
        self.add_child('box', box, box_rect)

        self.redraw()

    def set_text(self, text):
        self.children['box'][0].set_text(text)