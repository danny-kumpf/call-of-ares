import copy
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class Graphical:
    """
    Abstract base class for graphical objects. These objects have image and
    size members.
    """
    def __init__(self, graphics_master):
        self.grm = graphics_master
        self.master = graphics_master.master
        self.pixel_map = {}
        self.size = None  # subclasses override
        self.image = None  # subclasses override
        self.old_image = None
        self.parent = None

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
        OW = 12
        IW = 4
        pygame.draw.rect(
            self.image,
            (0, 0, 0),
            (0, 0, self.size[0], self.size[1]),
            OW
        )
        pygame.draw.rect(
            self.image,
            HIGHLIGHT_CLR,
            (3, 3, self.size[0]-OW//2, self.size[1]-OW//2),
            IW
        )
        #self.parent.redraw_one(self)

    def un_highlight(self):
        self.image = self.old_image
        self.old_image = None
