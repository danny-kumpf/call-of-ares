from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import copy
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class Graphical:
    """
    Abstract base class for graphical objects. These objects have image and
    size members.
    """
    def __init__(self, graphics_master, size):
        self.grm = graphics_master
        self.master = graphics_master.master
        self.size = size  # subclasses override
        self.image = pygame.Surface(size)  # subclasses override
        self.old_image = None
        self.parent = None
        self.children = GroupOfGraphics()
        self.pixel_map = {}

        # Constants
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)

    def create_pixel_map(self):
        for idx in range(self.size[0]):
            for jdx in range(self.size[1]):
                self.pixel_map[(idx, jdx)] = []

    def highlight(self):
        """
        Display a highlighted border for this object's image
        :return:
        """
        self.old_image = copy.copy(self.image)
        HIGHLIGHT_CLR = (0, 255, 0)
        #HIGHLIGHT_CLR = (255, 225, 0)
        OW = 7
        IW = 3
        amt_in = OW//2
        pygame.draw.rect(
            self.image,
            (0, 0, 0),
            (0, 0, self.size[0], self.size[1]),
            OW
        )
        pygame.draw.rect(
            self.image,
            HIGHLIGHT_CLR,
            (amt_in, amt_in, self.size[0]-2*amt_in, self.size[1]-2*amt_in),
            IW
        )
        if self.parent is not None:
            self.parent.redraw_child(self)

    def un_highlight(self):
        self.image = self.old_image
        self.old_image = None
        if self.parent is not None:
            self.parent.redraw_child(self)

    @staticmethod
    def center_outer_inner(outer_size, inner_size):
        x = (outer_size[0] - inner_size[0])/2
        y = (outer_size[1] - inner_size[1])/2
        return x, y