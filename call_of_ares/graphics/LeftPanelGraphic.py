from call_of_ares.graphics.BoxContainer import BoxContainer
from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.HeroCard import HeroCard
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGraphic(Graphical):
    def __init__(self, graphics_master, player_idx):
        super().__init__(graphics_master)

        self.BORDER_CLR = self.grm.PLAYER_COLORS[player_idx]
        self.BORDER_WIDTH = 7
        self.size = self.grm.LEFT_PANEL_RECT[2:]

        # Quick enum for LabeledBox orientation
        X_ORIENT = 0
        Y_ORIENT = 1

        # Set up the dice containers
        self.DICE_X = 400
        self.DICE_Y = 20
        self.DICE_W = 80
        self.DICE_H = 280
        self.DICE_GAP = 10

        self.ready_rect = pygame.Rect(self.DICE_X, self.DICE_Y, self.DICE_W, self.DICE_H)
        self.ready = BoxContainer(self.grm,
                                'READY',
                                self.ready_rect[2:],
                                Y_ORIENT,
                                player_idx)

        self.used_rect = pygame.Rect(self.DICE_X+1*(self.DICE_W + self.DICE_GAP),
                          self.DICE_Y,
                          self.DICE_W,
                          self.DICE_H)
        self.used = BoxContainer(self.grm,
                               'USED',
                               self.used_rect[2:],
                               Y_ORIENT,
                               player_idx)

        self.spent_rect = pygame.Rect(self.DICE_X+2*(self.DICE_W + self.DICE_GAP),
                           self.DICE_Y,
                           self.DICE_W,
                           self.DICE_H)
        self.spent = BoxContainer(self.grm,
                                'SPENT',
                                self.spent_rect[2:],
                                Y_ORIENT,
                                player_idx)

        self.bag_rect = pygame.Rect(self.DICE_X+3*(self.DICE_W + self.DICE_GAP),
                         self.DICE_Y,
                         self.DICE_W,
                         self.DICE_H)
        self.bag = BoxContainer(self.grm,
                              'BAG',
                              self.bag_rect[2:],
                              Y_ORIENT,
                              player_idx)

        # Set up the consumables containers
        self.artifacts_rect = pygame.Rect(self.DICE_X, 350, 300, 110)
        self.artifacts = BoxContainer(self.grm,
                                      'ARTIFACTS',
                                      self.artifacts_rect[2:],
                                      X_ORIENT,
                                      player_idx)

        self.crowns_rect = pygame.Rect(self.DICE_X, 480, 300, 110)
        self.crowns = BoxContainer(self.grm,
                                   'CROWNS',
                                   self.crowns_rect[2:],
                                   X_ORIENT,
                                   player_idx)

        self.altars_rect = pygame.Rect(self.DICE_X, 610, 300, 110)
        self.altars = BoxContainer(self.grm,
                                   'ALTARS',
                                   self.altars_rect[2:],
                                   X_ORIENT,
                                   player_idx)

        self.hero_cards = []
        self.hero_card_rects = []

        self.rect_list = [
            self.artifacts_rect,
            self.crowns_rect,
            self.altars_rect,
            self.ready_rect,
            self.used_rect,
            self.spent_rect,
            self.bag_rect
        ]

        self.containers = [
            self.artifacts,
            self.crowns,
            self.altars,
            self.ready,
            self.used,
            self.spent,
            self.bag
        ]

        self.dice_containers = {
            'READY': self.ready,
            'USED': self.used,
            'SPENT': self.spent,
            'BAG': self.bag
        }

        self.image = pygame.Surface(self.size)
        self.construct_image()

        #self.create_pixel_map()

    def construct_image(self):
        self.image.fill(self.grm.BKGD_CLR)
        pygame.draw.rect(
            self.image,
            self.BORDER_CLR,
            (0, 0, self.size[0], self.size[1]),
            self.BORDER_WIDTH
        )
        self.redraw()

    def add_hero_card(self, hero_card):
        self.hero_cards.append(hero_card)
        x = 10 if len(self.hero_cards) == 1 else 20 + self.hero_cards[0].size[0]
        card_rect = pygame.Rect(x,
                                10,
                                hero_card.size[0],
                                hero_card.size[1])
        self.hero_card_rects.append(card_rect)
        self.rect_list.append(card_rect)
        self.containers.append(hero_card)

    def redraw(self):
        self.image.blit(self.artifacts.image, self.artifacts_rect[0:2])
        self.image.blit(self.crowns.image, self.crowns_rect[0:2])
        self.image.blit(self.altars.image, self.altars_rect[0:2])
        self.image.blit(self.ready.image, self.ready_rect[0:2])
        self.image.blit(self.used.image, self.used_rect[0:2])
        self.image.blit(self.spent.image, self.spent_rect[0:2])
        self.image.blit(self.bag.image, self.bag_rect[0:2])
        for idx in range(len(self.hero_cards)):
            self.image.blit(self.hero_cards[idx].image,
                            self.hero_card_rects[idx][0:2])

    def populate_pixel_map(self):
        pass

    def which_rect_clicked(self, pos):
        for idx in range(len(self.rect_list)):
            if self.rect_list[idx].collidepoint(pos):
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
            inner_pos = (pos[0] - self.rect_list[idx][0],
                         pos[1] - self.rect_list[idx][1])
            obj_list = self.containers[idx].get_clicked(inner_pos)
        return obj_list
