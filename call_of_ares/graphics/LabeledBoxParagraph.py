from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.BoxParagraph import BoxParagraph
from call_of_ares.graphics.BoxWithText import BoxWithText
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LabeledBoxParagraph(Graphical):
    """
    Combination of a single BoxWithText (representing the box header) and
    BoxContainer (representing the contents)
    """
    def __init__(self, grm, size, text, text_sz, text_clr,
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

        bp_rect = pygame.Rect(0,
                              header_rect[3] - border_w,
                              self.size[0],
                              self.size[1] - (header_rect[3] - border_w))
        bp = BoxParagraph(grm,
                          bp_rect[2:],
                          box_clr,
                          text='',
                          text_sz=25,
                          text_clr=(0, 0, 0),
                          border_w=border_w,
                          border_clr=border_clr)
        self.add_child('box', bp, bp_rect)

        self.redraw()

    def set_text(self, text):
        self.children['box'][0].set_text(text)
