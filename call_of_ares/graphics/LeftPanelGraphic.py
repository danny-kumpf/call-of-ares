from call_of_ares.graphics.BoxContainer import BoxContainer
from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGraphic(Graphical):
    def __init__(self, graphics_master, player_idx):
        super().__init__(graphics_master)

        self.BORDER_CLR = self.grm.PLAYER_COLORS[player_idx]
        self.BORDER_WIDTH = 7
        self.size = self.grm.LEFT_PANEL_RECT[2:]

        self.sub_graphics = GroupOfGraphics()

        # Quick enum for LabeledBox orientation
        X_ORIENT = 0
        Y_ORIENT = 1

        # Set up the dice containers
        self.DICE_X = 400
        self.DICE_Y = 20
        self.DICE_W = 80
        self.DICE_H = 280
        self.DICE_GAP = 10

        ready_rect = pygame.Rect(self.DICE_X, self.DICE_Y, self.DICE_W, self.DICE_H)
        ready = BoxContainer(self.grm,
                                'READY',
                                ready_rect[2:],
                                Y_ORIENT,
                                player_idx)
        self.sub_graphics.add('ready', ready, ready_rect)

        used_rect = pygame.Rect(self.DICE_X+1*(self.DICE_W + self.DICE_GAP),
                          self.DICE_Y,
                          self.DICE_W,
                          self.DICE_H)
        used = BoxContainer(self.grm,
                               'USED',
                               used_rect[2:],
                               Y_ORIENT,
                               player_idx)
        self.sub_graphics.add('used', used, used_rect)

        spent_rect = pygame.Rect(self.DICE_X+2*(self.DICE_W + self.DICE_GAP),
                           self.DICE_Y,
                           self.DICE_W,
                           self.DICE_H)
        spent = BoxContainer(self.grm,
                                'SPENT',
                                spent_rect[2:],
                                Y_ORIENT,
                                player_idx)
        self.sub_graphics.add('spent', spent, spent_rect)

        bag_rect = pygame.Rect(self.DICE_X+3*(self.DICE_W + self.DICE_GAP),
                         self.DICE_Y,
                         self.DICE_W,
                         self.DICE_H)
        bag = BoxContainer(self.grm,
                              'BAG',
                              bag_rect[2:],
                              Y_ORIENT,
                              player_idx)
        self.sub_graphics.add('bag', bag, bag_rect)

        # Set up the consumables containers
        consumables_rect = pygame.Rect(self.DICE_X, 350, 300, 110)
        consumables = BoxContainer(self.grm,
                                        'CONSUMABLES',
                                        consumables_rect[2:],
                                        X_ORIENT,
                                        player_idx)
        self.sub_graphics.add('consumables', consumables, consumables_rect)

        tokens_rect = pygame.Rect(self.DICE_X, 480, 300, 110)
        tokens = BoxContainer(self.grm,
                                   'TOKENS',
                                   tokens_rect[2:],
                                   X_ORIENT,
                                   player_idx)
        self.sub_graphics.add('tokens', tokens, tokens_rect)

        blessings_rect = pygame.Rect(self.DICE_X, 610, 300, 110)
        blessings = BoxContainer(self.grm,
                                      'BLESSINGS',
                                      blessings_rect[2:],
                                      X_ORIENT,
                                      player_idx)
        self.sub_graphics.add('blessings', blessings, blessings_rect)

        self.hero_cards = []
        self.hero_card_rects = []

        self.dice_containers = {
            'READY': self.sub_graphics['ready'][0],
            'USED': self.sub_graphics['used'][0],
            'SPENT': self.sub_graphics['spent'][0],
            'BAG': self.sub_graphics['bag'][0]
        }

        self.image = pygame.Surface(self.size)
        self.construct_image()

        self.n_hc = 0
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
        x = (10 if self.n_hc == 0
             else 20 + self.sub_graphics['hero_card_0'][0].size[0])
        card_rect = pygame.Rect(x,
                                10,
                                hero_card.size[0],
                                hero_card.size[1])
        self.sub_graphics.add('hero_card_%i' % self.n_hc, hero_card, card_rect)
        self.n_hc += 1

    def redraw_one(self, graphic):
        idx = self.sub_graphics.find(graphic)
        if idx >= 0:
            self.draw_at(idx)

    def draw_at(self, idx):
        """
        Draw the sub-graphic at this index
        :param idx:
        :return:
        """
        self.image.blit(self.sub_graphics.graphics[idx].image,
                        self.sub_graphics.rects[idx][0:2])

    def redraw(self):
        for idx in range(self.sub_graphics.n):
            self.sub_graphics.graphics[idx].update()
            self.draw_at(idx)

    def populate_pixel_map(self):
        pass

    def which_rect_clicked(self, pos):
        for idx in range(self.sub_graphics.n):
            if self.sub_graphics.rects[idx].collidepoint(pos):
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
            inner_pos = (pos[0] - self.sub_graphics.rects[idx][0],
                         pos[1] - self.sub_graphics.rects[idx][1])
            obj_list = self.sub_graphics.graphics[idx].get_clicked(inner_pos)
        return obj_list
