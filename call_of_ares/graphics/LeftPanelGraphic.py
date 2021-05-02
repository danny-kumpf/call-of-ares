from call_of_ares.graphics.LabeledBox import LabeledBox
from call_of_ares.graphics.TestClass import SimpleGraphic
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGraphic:
    def __init__(self, graphics_master, player_idx):
        self.grm = graphics_master
        self.master = self.grm.master

        self.BORDER_CLR = self.grm.PLAYER_COLORS[player_idx]
        self.BORDER_WIDTH = 7
        self.size = self.grm.LEFT_PANEL_RECT[2:]

        self.artifacts = LabeledBox(self.grm, 'ARTIFACTS', (400, 110), 0, player_idx)
        self.artifacts_pos = (300, 350)

        self.crowns = LabeledBox(self.grm, 'CROWNS', (400, 110), 0, player_idx)
        self.crowns_pos = (300, 480)

        self.altars = LabeledBox(self.grm, 'ALTARS', (400, 110), 0, player_idx)
        self.altars_pos = (300, 610)

        self.DICE_X = 300
        self.DICE_Y = 20
        self.DICE_W = 80
        self.DICE_H = 290
        self.DICE_GAP = 10
        self.ready = LabeledBox(self.grm, 'READY', (self.DICE_W, self.DICE_H),
                                1, player_idx)
        self.ready_pos = (self.DICE_X, self.DICE_Y)

        self.used = LabeledBox(self.grm, 'USED', (self.DICE_W, self.DICE_H ),
                               1, player_idx)
        self.used_pos = (self.DICE_X+1*(self.DICE_W + self.DICE_GAP),
                         self.DICE_Y)

        self.spent = LabeledBox(self.grm, 'SPENT', (self.DICE_W, self.DICE_H ),
                                1, player_idx)
        self.spent_pos = (self.DICE_X+2*(self.DICE_W + self.DICE_GAP),
                          self.DICE_Y)

        self.bag = LabeledBox(self.grm, 'BAG', (self.DICE_W, self.DICE_H ),
                              1, player_idx)
        self.bag_pos = (self.DICE_X+3*(self.DICE_W + self.DICE_GAP),
                        self.DICE_Y)
        self.dice_containers = {
            'READY': self.ready,
            'USED': self.used,
            'SPENT': self.spent,
            'BAG': self.bag
        }

        self.image = None
        self.construct_image()

        self.pixel_map = self.create_pixel_map()

    def construct_image(self):
        self.image = pygame.Surface(self.size)
        self.image.fill(self.grm.BKGD_CLR)
        pygame.draw.rect(
            self.image,
            self.BORDER_CLR,
            (0, 0, self.size[0], self.size[1]),
            self.BORDER_WIDTH
        )
        self.redraw()

    def redraw(self):
        self.image.blit(self.artifacts.image, self.artifacts_pos)
        self.image.blit(self.crowns.image, self.crowns_pos)
        self.image.blit(self.altars.image, self.altars_pos)
        self.image.blit(self.ready.image, self.ready_pos)
        self.image.blit(self.used.image, self.used_pos)
        self.image.blit(self.spent.image, self.spent_pos)
        self.image.blit(self.bag.image, self.bag_pos)

    def create_pixel_map(self):
        pixel_map = {}
        for idx in range(self.size[0]):
            for jdx in range(self.size[1]):
                pixel_map[(idx, jdx)] = []
        return pixel_map