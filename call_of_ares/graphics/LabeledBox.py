from call_of_ares.graphics.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LabeledBox(Graphical):
    """
    Box with a header with centered text. Two different background colors.
    """
    def __init__(self, grm, header, size, text_sz, header_clr, box_clr,
                 border_w=4, border_clr=(0, 0, 0)):
        super().__init__(grm)
        self.size = size
        self.header = header

        # Constants
        self.BOX_BKG_CLR = box_clr   # light gray
        self.HEADER_BKG_CLR = header_clr  # dark gray
        self.TEXT_COLOR = (255, 255, 255)  # white
        self.BORDER_CLR = border_clr  # black
        self.BORDER_WIDTH = border_w
        self.TEXT_HEIGHT = text_sz
        self.FONT = pygame.font.Font(None, self.TEXT_HEIGHT)
        self.HEADER_RECT = (0,
                            0,
                            self.size[0],
                            self.TEXT_HEIGHT + 5)
        self.BOX_RECT = (0,
                         self.HEADER_RECT[3] - self.BORDER_WIDTH/2,
                         self.size[0],
                         self.size[1] - (self.HEADER_RECT[3] - self.BORDER_WIDTH/2))

        self.box_image = pygame.Surface(self.BOX_RECT[2:])
        self.header_image = pygame.Surface(self.HEADER_RECT[2:])

        self.image = pygame.Surface(self.size)
        self.construct_image()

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

        # Box background and border
        self.box_image.fill(self.BOX_BKG_CLR)
        pygame.draw.rect(
            self.box_image,
            self.BORDER_CLR,
            (0, 0, self.BOX_RECT[2], self.BOX_RECT[3]),
            self.BORDER_WIDTH
        )

        self.redraw()

    def redraw(self):
        """
        all redraw() methods blit each of this object's sub-surfaces onto its
        image
        :return:
        """
        self.image.blit(self.box_image, self.BOX_RECT[0:2])
        self.image.blit(self.header_image, self.HEADER_RECT[0:2])

    @staticmethod
    def center_in_other_rect(outer_rect, inner_rect):
        x = (outer_rect[0] - inner_rect[0])/2
        y = (outer_rect[1] - inner_rect[1])/2
        return x, y