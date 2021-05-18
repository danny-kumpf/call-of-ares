from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.BoxArray import BoxArray
from call_of_ares.graphics.DicePurchaseIcon import DicePurchaseIcon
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

        dice_store_rect = pygame.Rect(
            0,
            header_rect[1] + header_rect[3] - self.BORDER_WIDTH,
            self.size[0],
            self.size[1] - (header_rect[1] + header_rect[3] - self.BORDER_WIDTH)
        )
        dice_store = BoxArray(
            self.grm,
            size=dice_store_rect[2:],
            dimensions=(4, 3),
            color=(150, 150, 150),
            border_w=self.BORDER_WIDTH,
            gap=3
        )
        self.add_child('dice_store', dice_store, dice_store_rect)
        self.n_icons_added = 1

        # purchase_rect = pygame.Rect(
        #     0,
        #     header_rect[1] + header_rect[3] - self.BORDER_WIDTH,
        #     self.size[0]//2,
        #     self.size[1] - (header_rect[1] + header_rect[3] - self.BORDER_WIDTH)
        # )
        # purchase = BoxContainer(
        #     self.grm,
        #     size=purchase_rect[2:],
        #     orientation=1,
        #     color=(150, 150, 150),
        #     border_w=self.BORDER_WIDTH,
        #     gap=3
        # )
        # self.add_child('purchase', purchase, purchase_rect)

        self.redraw()

    def get_clicked(self, pos):
        player = self.children['dice_store'][0].children.graphics[0].game_obj.player
        if player.in_purchase_phase:
            return super().get_clicked(pos)
        else:
            return [self.game_obj]

    def add_purchase_icon(self, graphic):
        idx = self.n_icons_added % 4
        jdx = self.n_icons_added // 4
        self.children['dice_store'][0].add(graphic, idx, jdx)
        self.n_icons_added += 1
