from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.BoxArray import BoxArray
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LabeledBoxArray(Graphical):
    """
    Combination of a single BoxWithText (representing the box header) and
    BoxArray (representing the contents)
    """
    def __init__(self, grm, size, dimensions, text, text_sz, text_clr,
                 header_clr, box_clr, border_w, border_clr):
        super().__init__(grm, size)

        header_rect = pygame.Rect(0, 0, self.size[0], text_sz + 5)
        header = BoxWithText(grm,
                             header_rect[2:],
                             header_clr,
                             text,
                             text_sz,
                             text_clr,
                             border_w=border_w,
                             border_clr=border_clr)
        self.add_child('label', header, header_rect)

        bc_rect = pygame.Rect(0,
                              header_rect[3] - border_w,
                              self.size[0],
                              self.size[1] - (header_rect[3] - border_w))
        bc = BoxArray(grm,
                      bc_rect[2:],
                      dimensions,
                      box_clr,
                      border_w=border_w,
                      border_clr=border_clr,
                      gap=3)
        self.add_child('array', bc, bc_rect)

        self.redraw()

    def add(self, graphic, idx=None, jdx=None, name=None):
        self.children['array'][0].add(graphic, idx, jdx, name)

    def get_bounding_rect_size(self):
        return self.children['array'][0].get_bounding_rect_size()

    # TODO: Not implemented
    # def remove(self, graphic):
    #     self.children['array'][0].remove(graphic)
