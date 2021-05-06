from call_of_ares.graphics.LabeledBoxContainer import LabeledBoxContainer
from call_of_ares.graphics.OutlinedBox import OutlinedBox
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGraphic(OutlinedBox):
    def __init__(self, graphics_master, player_idx):
        super().__init__(
            graphics_master,
            size=graphics_master.LEFT_PANEL_RECT[2:],
            color=(255, 255, 255),
            border_w=7,
            border_clr=graphics_master.PLAYER_COLORS[player_idx]
        )

        self.children = GroupOfGraphics()

        # Quick enum for LabeledBox orientation
        X_ORIENT = 0
        Y_ORIENT = 1

        # Set up the dice containers
        self.DICE_X = 400
        self.DICE_Y = 20
        self.DICE_W = 80
        self.DICE_H = 280
        self.DICE_GAP = 10
        self.CONTAINER_BW = 3

        ready_rect = pygame.Rect(self.DICE_X, self.DICE_Y, self.DICE_W, self.DICE_H)
        ready = LabeledBoxContainer(self.grm,
                                    size=ready_rect[2:],
                                    orientation=Y_ORIENT,
                                    text='READY',
                                    text_sz=30,
                                    text_clr=self.WHITE,
                                    header_clr=self.grm.DARK_PLAYER_COLORS[player_idx],
                                    box_clr=self.grm.LIGHT_PLAYER_COLORS[player_idx],
                                    border_w=self.CONTAINER_BW,
                                    border_clr=self.BLACK)
        self.children.add('ready', ready, ready_rect, self)

        used_rect = pygame.Rect(self.DICE_X+1*(self.DICE_W + self.DICE_GAP),
                          self.DICE_Y,
                          self.DICE_W,
                          self.DICE_H)
        used = LabeledBoxContainer(self.grm,
                                   size=used_rect[2:],
                                   orientation=Y_ORIENT,
                                   text='USED',
                                   text_sz=30,
                                   text_clr=self.WHITE,
                                   header_clr=self.grm.DARK_PLAYER_COLORS[player_idx],
                                   box_clr=self.grm.LIGHT_PLAYER_COLORS[player_idx],
                                   border_w=self.CONTAINER_BW,
                                   border_clr=self.BLACK)
        self.children.add('used', used, used_rect, self)

        spent_rect = pygame.Rect(self.DICE_X+2*(self.DICE_W + self.DICE_GAP),
                           self.DICE_Y,
                           self.DICE_W,
                           self.DICE_H)
        spent = LabeledBoxContainer(self.grm,
                                    size=spent_rect[2:],
                                    orientation=Y_ORIENT,
                                    text='SPENT',
                                    text_sz=30,
                                    text_clr=self.WHITE,
                                    header_clr=self.grm.DARK_PLAYER_COLORS[player_idx],
                                    box_clr=self.grm.LIGHT_PLAYER_COLORS[player_idx],
                                    border_w=self.CONTAINER_BW,
                                    border_clr=self.BLACK)
        self.children.add('spent', spent, spent_rect, self)

        bag_rect = pygame.Rect(self.DICE_X+3*(self.DICE_W + self.DICE_GAP),
                         self.DICE_Y,
                         self.DICE_W,
                         self.DICE_H)
        bag = LabeledBoxContainer(self.grm,
                                  size=bag_rect[2:],
                                  orientation=Y_ORIENT,
                                  text='BAG',
                                  text_sz=30,
                                  text_clr=self.WHITE,
                                  header_clr=self.grm.DARK_PLAYER_COLORS[player_idx],
                                  box_clr=self.grm.LIGHT_PLAYER_COLORS[player_idx],
                                  border_w=self.CONTAINER_BW,
                                  border_clr=self.BLACK)
        self.children.add('bag', bag, bag_rect, self)

        # Set up the consumables containers
        consumables_rect = pygame.Rect(self.DICE_X, 350, 300, 110)
        consumables = LabeledBoxContainer(self.grm,
                                          size=consumables_rect[2:],
                                          orientation=X_ORIENT,
                                          text='CONSUMABLES',
                                          text_sz=30,
                                          text_clr=self.WHITE,
                                          header_clr=self.grm.DARK_PLAYER_COLORS[player_idx],
                                          box_clr=self.grm.LIGHT_PLAYER_COLORS[player_idx],
                                          border_w=self.CONTAINER_BW,
                                          border_clr=self.BLACK)
        self.children.add('consumables', consumables, consumables_rect, self)

        tokens_rect = pygame.Rect(self.DICE_X, 480, 300, 110)
        tokens = LabeledBoxContainer(self.grm,
                                     size=tokens_rect[2:],
                                     orientation=X_ORIENT,
                                     text='TOKENS',
                                     text_sz=30,
                                     text_clr=self.WHITE,
                                     header_clr=self.grm.DARK_PLAYER_COLORS[player_idx],
                                     box_clr=self.grm.LIGHT_PLAYER_COLORS[player_idx],
                                     border_w=self.CONTAINER_BW,
                                     border_clr=self.BLACK)
        self.children.add('tokens', tokens, tokens_rect, self)

        blessings_rect = pygame.Rect(self.DICE_X, 610, 300, 110)
        blessings = LabeledBoxContainer(self.grm,
                                        size=blessings_rect[2:],
                                        orientation=X_ORIENT,
                                        text='BLESSINGS',
                                        text_sz=30,
                                        text_clr=self.WHITE,
                                        header_clr=self.grm.DARK_PLAYER_COLORS[player_idx],
                                        box_clr=self.grm.LIGHT_PLAYER_COLORS[player_idx],
                                        border_w=self.CONTAINER_BW,
                                        border_clr=self.BLACK)
        self.children.add('blessings', blessings, blessings_rect, self)

        self.hero_cards = []
        self.hero_card_rects = []

        self.dice_containers = {
            'READY': self.children['ready'][0],
            'USED': self.children['used'][0],
            'SPENT': self.children['spent'][0],
            'BAG': self.children['bag'][0]
        }

        self.n_hc = 0
        self.redraw()
        #self.create_pixel_map()

    def add_hero_card(self, hero_card):
        x = (10 if self.n_hc == 0
             else 20 + self.children['hero_card_0'][0].size[0])
        card_rect = pygame.Rect(x,
                                10,
                                hero_card.size[0],
                                hero_card.size[1])
        self.children.add('hero_card_%i' % self.n_hc, hero_card, card_rect, self)
        self.n_hc += 1

    def redraw_child(self, graphic):
        idx = self.children.find(graphic)
        if idx >= 0:
            self.draw_at(idx)

    def draw_at(self, idx):
        """
        Draw the sub-graphic at this index
        :param idx:
        :return:
        """
        self.image.blit(self.children.graphics[idx].image,
                        self.children.rects[idx][0:2])

    def redraw(self):
        for idx in range(self.children.n):
            self.draw_at(idx)
        if self.parent is not None:
            self.parent.redraw_child(self)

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
