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
                              header_rect[3] - border_w,
                              self.size[0],
                              self.size[1] - (header_rect[3] - border_w))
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

    def which_rect_clicked(self, pos):
        for idx in range(self.children.n):
            if self.children.rects[idx].collidepoint(pos):
                return idx
        return -1

    def get_clicked(self, pos):
        """
        Given the mouse position of a click (internal coordinates for this obejct),
        return the list of game objects that the click was on.
        :param pos:
        :return:
        """
        idx = self.which_rect_clicked(pos)
        if idx < 0:
            obj_list = []
        else:
            inner_pos = (pos[0] - self.children.rects[idx][0],
                         pos[1] - self.children.rects[idx][1])
            obj_list = self.children.graphics[idx].get_clicked(inner_pos)
        return obj_list