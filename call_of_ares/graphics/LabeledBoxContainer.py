from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.BoxContainer import BoxContainer
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LabeledBoxContainer(Graphical):
    """
    Combination of a single BoxWithText (representing the box header) and
    BoxContainer (representing the contents)
    """
    def __init__(self, grm, size, orientation, text, text_sz, text_clr,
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
        self.children.add('label', header, header_rect, self)

        bc_rect = pygame.Rect(0,
                              header_rect[3] - (border_w//2+1),
                              self.size[0],
                              self.size[1] - (header_rect[3] - (border_w//2+1)))
        bc = BoxContainer(grm,
                          bc_rect[2:],
                          orientation,
                          box_clr,
                          border_w=border_w,
                          border_clr=border_clr)
        self.children.add('container', bc, bc_rect, self)

        self.redraw()

    def add(self, graphic):
        self.children['container'][0].add(graphic)

    def remove(self, graphic):
        self.children['container'][0].remove(graphic)

    def redraw_child(self, graphic):
        idx = self.children.find(graphic)
        if idx >= 0:
            self.draw_at(idx)

    def redraw(self):
        """
        Redraw all children
        :return:
        """
        # Note: Don't need to refresh background since full img is covered
        for idx in range(self.children.n):
            self.draw_at(idx)
        if self.parent is not None:
            self.parent.redraw_child(self)

    def draw_at(self, idx):
        """
        Draw the child graphic at this index.
        :param idx:
        :return:
        """
        self.image.blit(self.children.graphics[idx].image,
                        self.children.rects[idx][0:2])

    def get_clicked(self, pos):
        return self.pixel_map[pos]