from call_of_ares.graphics.LabeledBox import LabeledBox
from call_of_ares.graphics.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxContainer(Graphical):
    """
    Labeled box that contains a single row or column of objects. Objects can be
    added or removed, and the box will arrange them nicely
    """
    def __init__(self, grm, header, size, orientation, player_idx):
        super().__init__(grm)
        self.size = size
        self.header = header
        self.orientation = orientation  # 0 for x, 1 for y

        # Constants
        self.BOX_BKG_CLR = self.grm.LIGHT_PLAYER_COLORS[player_idx]   # light gray
        self.HEADER_BKG_CLR = self.grm.DARK_PLAYER_COLORS[player_idx]  # dark gray
        self.TEXT_COLOR = (255, 255, 255)  # white
        self.BORDER_CLR = (0, 0, 0)  # black
        self.BORDER_WIDTH = 5
        self.TEXT_HEIGHT = 30
        self.GAP = 10  # nominal gap between items
        self.FONT = pygame.font.Font(None, self.TEXT_HEIGHT)
        self.HEADER_RECT = (0,
                            0,
                            self.size[0],
                            self.TEXT_HEIGHT + 5)
        self.BOX_RECT = (0,
                         self.HEADER_RECT[3] - self.BORDER_WIDTH,
                         self.size[0],
                         self.size[1] - (self.HEADER_RECT[3] - self.BORDER_WIDTH))

        self.contents = []
        self.contents_size = None

        self.box_image = pygame.Surface(self.BOX_RECT[2:])
        self.header_image = pygame.Surface(self.HEADER_RECT[2:])

        self.image = pygame.Surface(self.size)
        self.construct_image()
        self.create_pixel_map()

    def construct_image(self):
        # Header background and border
        self.header_image.fill(self.HEADER_BKG_CLR)
        pygame.draw.rect(
            self.header_image,
            self.BORDER_CLR,
            (0, 0, self.HEADER_RECT[2], self.HEADER_RECT[3]),
            self.BORDER_WIDTH
        )

        # Header text
        text_surface = self.FONT.render("%s" % self.header,
                                        True,
                                        self.TEXT_COLOR,
                                        self.HEADER_BKG_CLR)
        self.header_image.blit(
            text_surface,
            self.center_in_other_rect(self.HEADER_RECT[2:],
                                      text_surface.get_rect()[2:])
        )

        self.update_box_image()
        self.redraw()

    def redraw(self):
        self.image.blit(self.box_image, self.BOX_RECT[0:2])
        self.image.blit(self.header_image, self.HEADER_RECT[0:2])

    def add_graphic(self, graphic):
        self.contents.append(graphic)
        if self.contents_size is None:
            self.contents_size = graphic.graphic.size
        self.update_box_image()
        self.redraw()

    def remove_graphic(self, graphic):
        if graphic in self.contents:
            self.contents.remove(graphic)
            self.update_box_image()
            self.redraw()

    def update_box_image(self):
        """
        Draw all of this box's contents onto the box image
        :return:
        """
        # Box background and border
        self.box_image.fill(self.BOX_BKG_CLR)
        pygame.draw.rect(
            self.box_image,
            self.BORDER_CLR,
            (0, 0, self.BOX_RECT[2], self.BOX_RECT[3]),
            self.BORDER_WIDTH
        )

        # Box contents
        if self.orientation == 0:
            top_lefts = self.get_top_lefts_x(self.BOX_RECT[2:],
                                             self.contents_size,
                                             len(self.contents),
                                             self.GAP)
        else:
            top_lefts = self.get_top_lefts_y(self.BOX_RECT[2:],
                                             self.contents_size,
                                             len(self.contents),
                                             self.GAP)
        self.create_pixel_map()  # clear it
        for idx in range(len(top_lefts)):
            modified_pix = self.box_image.blit(self.contents[idx].graphic.image,
                                               tuple(top_lefts[idx]))
            for i in range(modified_pix[2]):
                for j in range(modified_pix[3]):
                    abs_pos = (self.BOX_RECT[0] + modified_pix[0] + i,
                               self.BOX_RECT[1] + modified_pix[1] + j)

                    # Overwrite what was there already. Only one thing per pixel.
                    self.pixel_map[abs_pos] = [self.contents[idx]]

    def center_in_other_rect(self, outer_rect, inner_rect):
        x = (outer_rect[0] - inner_rect[0])/2
        y = (outer_rect[1] - inner_rect[1])/2
        return x, y

    def get_top_lefts_x(self, outer_dims, inner_dims, n, buffer=0):
        """
        For placing n items of rect inner_dims inside of outer_dims, along the
        x dimension, return the list of top left corners
        """
        # TODO: can decrease num of args by using class members
        # TODO: Can easily make this work even if all items are not the same size
        if n == 0:
            return []

        y = (outer_dims[1] - inner_dims[1]) / 2
        top_lefts = [[buffer, y]]
        if n > 1:
            gap = min(self.GAP, (outer_dims[0]-2*buffer-n*inner_dims[0])/(n-1))
            for i in range(n-1):
                last_x = top_lefts[-1][0]
                top_lefts.append([last_x+inner_dims[0]+gap, y])

        return top_lefts

    def get_top_lefts_y(self, outer_dims, inner_dims, n, buffer=0):
        """
        For placing n items of rect inner_dims inside of outer_dims, along the
        y dimension, return the list of top left corners
        """
        if n == 0:
            return []

        x = (outer_dims[0] - inner_dims[0]) / 2
        top_lefts = [[x, buffer]]
        if n > 1:
            gap = min(self.GAP, (outer_dims[1]-2*buffer-n*inner_dims[1])/(n-1))
            for i in range(n-1):
                last_y = top_lefts[-1][1]
                top_lefts.append([x, last_y+inner_dims[1]+gap])

        return top_lefts