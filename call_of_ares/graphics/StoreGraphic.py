from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.BoxContainer import BoxContainer
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class StoreGraphic(Graphical):
    def __init__(self, graphics_master, size):
        super().__init__(
            graphics_master,
            size=size
        )
        self.game_obj = None

        # Quick enum for LabeledBox orientation
        X_ORIENT = 0
        STORE_HEADER_CLR = (60, 60, 60)

        self.BORDER_WIDTH = 3

        # Create the header
        self.HEADER_TEXT_SZ = 28
        header_rect = pygame.Rect(0, 0, self.size[0],
                                  self.HEADER_TEXT_SZ+5+2*self.BORDER_WIDTH)
        header = BoxWithText(self.grm,
                             size=header_rect[2:],
                             color=STORE_HEADER_CLR,
                             text='STORE (ENDS TURN)',
                             text_sz=self.HEADER_TEXT_SZ,
                             text_clr=self.WHITE,
                             border_w=self.BORDER_WIDTH)
        self.add_child('header', header, header_rect)

        blessings_sz = 85
        bc_rect = pygame.Rect(0,
                              self.size[1] - blessings_sz,
                              self.size[0],
                              blessings_sz)
        # bc = BoxContainer(self.grm,
        #                   bc_rect[2:],
        #                   X_ORIENT,
        #                   (150, 150, 150),
        #                   border_w=self.BORDER_WIDTH,
        #                   border_clr=(0, 0, 0))
        # self.add_child('container', bc, bc_rect)

        self.redraw()

    # def add_blessing(self, blessing):
    #     self.children['container'][0].add(blessing)
    #
    # def remove_blessing(self, blessing):
    #     self.children['container'][0].remove(blessing)

    def get_clicked(self, pos):
        return [self.game_obj]
