from call_of_ares.graphics.generic.LabeledBoxContainer import LabeledBoxContainer
from call_of_ares.graphics.generic.LabeledBoxArray import LabeledBoxArray
from call_of_ares.graphics.generic.LabeledBoxParagraph import LabeledBoxParagraph
from call_of_ares.graphics.StatsGraphic import StatsGraphic
from call_of_ares.graphics.generic.BoxContainer import BoxContainer
from call_of_ares.graphics.generic.OutlinedBox import OutlinedBox
from call_of_ares.graphics.generic.GroupOfGraphics import GroupOfGraphics
from call_of_ares.graphics.StoreGraphic import StoreGraphic
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGraphic(OutlinedBox):
    """
    Holds all of the graphics for a single player's tableu
    """
    def __init__(self, graphics_master, player_idx, left_panel_group):
        super().__init__(
            size=graphics_master.LEFT_PANEL_RECT[2:],
            color=(255, 255, 255),
            border_w=7,
            border_clr=gc.PLAYER_COLORS[player_idx]
        )
        self.grm = graphics_master
        self.master = graphics_master.master
        self.player_idx = player_idx
        self.children = GroupOfGraphics()
        self.left_panel_group = left_panel_group

        self.GAP = 10

        # Quick enum for LabeledBox orientation
        X_ORIENT = 0
        Y_ORIENT = 1

        # Set up the dice containers
        self.DICE_X = 400
        self.DICE_Y = self.BORDER_WIDTH + self.GAP
        self.DICE_W = 80
        self.DICE_H = 330  #280
        self.DICE_GAP = 10
        self.CONTAINER_BW = 3

        ready_rect = pygame.Rect(self.DICE_X, self.DICE_Y, self.DICE_W, self.DICE_H)
        ready = LabeledBoxContainer(size=ready_rect[2:],
                                    orientation=Y_ORIENT,
                                    text='READY',
                                    text_sz=30,
                                    text_clr=gc.WHITE,
                                    header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                    box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                    border_w=self.CONTAINER_BW,
                                    border_clr=gc.BLACK)
        ready.add_hoverable_description(
            "READY POOL\n\n"
            "The READY POOL contains dice that are available to use this turn."
        )
        self.add_child('ready', ready, ready_rect)

        used_rect = pygame.Rect(self.DICE_X+1*(self.DICE_W + self.DICE_GAP),
                                self.DICE_Y,
                                self.DICE_W,
                                self.DICE_H)
        used = LabeledBoxContainer(size=used_rect[2:],
                                   orientation=Y_ORIENT,
                                   text='USED',
                                   text_sz=30,
                                   text_clr=gc.WHITE,
                                   header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                   box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                   border_w=self.CONTAINER_BW,
                                   border_clr=gc.BLACK)
        used.add_hoverable_description(
            "USED POOL\n\n"
            "The USED POOL contains dice that have been used this turn."
            " These dice will be moved into the SPENT POOL at the end of the"
            " turn."
        )
        self.add_child('used', used, used_rect)

        spent_rect = pygame.Rect(self.DICE_X+2*(self.DICE_W + self.DICE_GAP),
                                 self.DICE_Y,
                                 self.DICE_W,
                                 self.DICE_H)
        spent = LabeledBoxContainer(size=spent_rect[2:],
                                    orientation=Y_ORIENT,
                                    text='SPENT',
                                    text_sz=30,
                                    text_clr=gc.WHITE,
                                    header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                    box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                    border_w=self.CONTAINER_BW,
                                    border_clr=gc.BLACK)
        spent.add_hoverable_description(
            "SPENT POOL\n\n"
            "The SPENT POOL contains dice that have been used on previous"
            " turns. These dice will be shuffled back into the bag when the"
            " player tries to draw from an empty bag."
        )
        self.add_child('spent', spent, spent_rect)

        bag_rect = pygame.Rect(self.DICE_X+3*(self.DICE_W + self.DICE_GAP),
                               self.DICE_Y,
                               self.DICE_W,
                               self.DICE_H)
        bag = LabeledBoxContainer(size=bag_rect[2:],
                                  orientation=Y_ORIENT,
                                  text='BAG',
                                  text_sz=30,
                                  text_clr=gc.WHITE,
                                  header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                  box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                  border_w=self.CONTAINER_BW,
                                  border_clr=gc.BLACK)
        bag.add_hoverable_description(
            "DICE BAG\n\n"
            "Each time the player draws a die, one die is selected at random"
            " from the DICE BAG and placed into the player's READY POOL."
        )
        self.add_child('bag', bag, bag_rect)

        # Set up the consumables containers
        consumables_rect = pygame.Rect(self.DICE_X, 480, 350, 110)
        consumables = LabeledBoxContainer(size=consumables_rect[2:],
                                          orientation=X_ORIENT,
                                          text='CONSUMABLES',
                                          text_sz=30,
                                          text_clr=gc.WHITE,
                                          header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                          box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                          border_w=self.CONTAINER_BW,
                                          border_clr=gc.BLACK)
        consumables.add_hoverable_description(
            "CONSUMABLES\n\n"
            "Each CONSUMABLE is a one-time-use item."
        )
        self.add_child('consumables', consumables, consumables_rect)

        tokens_rect = pygame.Rect(self.DICE_X, 357, 350, 110)
        tokens = LabeledBoxArray(size=tokens_rect[2:],
                                 dimensions=(4, 1),
                                 text='TOKENS',
                                 text_sz=30,
                                 text_clr=gc.WHITE,
                                 header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                 box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                 border_w=self.CONTAINER_BW,
                                 border_clr=gc.BLACK)
        tokens.add_hoverable_description(
            "TOKENS\n\n"
            "Each TOKEN is a one-time-use item. Players may store any number of"
            " each TOKEN type."
        )
        self.add_child('tokens', tokens, tokens_rect)

        blessings_rect = pygame.Rect(self.BORDER_WIDTH+self.GAP, 480, 370, 110)
        blessings = LabeledBoxContainer(size=blessings_rect[2:],
                                        orientation=X_ORIENT,
                                        text='BLESSINGS',
                                        text_sz=30,
                                        text_clr=gc.WHITE,
                                        header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                        box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                        border_w=self.CONTAINER_BW,
                                        border_clr=gc.BLACK)
        blessings.add_hoverable_description(
            "BLESSINGS\n\n"
            "Each BLESSING may be used once per turn."
        )
        self.add_child('blessings', blessings, blessings_rect)

        misc_top = blessings_rect[1] + blessings_rect[3] + self.GAP
        misc_rect = pygame.Rect(
            self.BORDER_WIDTH+self.GAP,
            misc_top,
            290,
            110)
        misc = LabeledBoxContainer(size=misc_rect[2:],
                                   orientation=X_ORIENT,
                                   text='MISC',
                                   text_sz=30,
                                   text_clr=gc.WHITE,
                                   header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                   box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                   border_w=self.CONTAINER_BW,
                                   border_clr=gc.BLACK)
        self.add_child('misc', misc, misc_rect)

        info_top = misc_rect[1] + misc_rect[3] + self.GAP
        info_rect = pygame.Rect(
            self.BORDER_WIDTH+self.GAP,
            info_top,
            misc_rect[2],
            self.size[1] - (info_top + self.BORDER_WIDTH + self.GAP))
        info = LabeledBoxParagraph(size=info_rect[2:],
                                   text='INFO',
                                   text_sz=30,
                                   text_clr=gc.WHITE,
                                   header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                                   box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                                   border_w=self.CONTAINER_BW,
                                   border_clr=gc.BLACK)
        self.add_child('info', info, info_rect)

        stats_rect = pygame.Rect(
            misc_rect[0] + misc_rect[2] + self.GAP,
            misc_top,
            110,
            self.size[1] - (misc_top + self.BORDER_WIDTH + self.GAP))
        stats = StatsGraphic(self.grm,
                             size=stats_rect[2:],
                             text_sz=30,
                             text_clr=gc.WHITE,
                             header_clr=gc.DARK_PLAYER_COLORS[player_idx],
                             box_clr=gc.LIGHT_PLAYER_COLORS[player_idx],
                             border_w=self.CONTAINER_BW,
                             border_clr=gc.BLACK,
                             player_idx=player_idx)
        self.add_child('stats', stats, stats_rect)

        # store_rect = pygame.Rect(
        #     stats_rect[0] + stats_rect[2] + self.GAP, 600, 310, 165)
        store_left = stats_rect[0] + stats_rect[2] + self.GAP
        store_rect = pygame.Rect(
            store_left,
            misc_top,
            self.size[0] - (store_left + self.BORDER_WIDTH + self.GAP),
            self.size[1] - (misc_top + self.BORDER_WIDTH + 95))
        store = StoreGraphic(self.grm,
                             size=store_rect[2:],
                             player_idx=player_idx)
        self.add_child('store', store, store_rect)

        blessing_store_top = store_rect[1] + store_rect[3] - store.BORDER_WIDTH
        blessing_store_rect = pygame.Rect(
            store_rect[0],
            blessing_store_top,
            store_rect[2],
            self.size[1] - (blessing_store_top + self.BORDER_WIDTH + self.GAP))
        blessing_store = BoxContainer(blessing_store_rect[2:],
                                      X_ORIENT,
                                      color=(150, 150, 150),
                                      border_w=self.CONTAINER_BW,
                                      border_clr=(0, 0, 0))
        blessing_store.add_hoverable_description(
            "AVAILABLE BLESSINGS\n\n"
            "These BLESSINGS are available for any player to take as a reward"
            " for a successful hit. BLESSINGS will be refreshed from the"
            " BLESSING deck when they are taken."
        )
        self.add_child('blessing_store', blessing_store, blessing_store_rect)

        self.hero_cards = []
        self.hero_card_rects = []

        # Make these easier to access. Though this is a holdover from before
        # .children existed.
        self.dice_containers = {
            'READY': self.children['ready'][0],
            'USED': self.children['used'][0],
            'SPENT': self.children['spent'][0],
            'BAG': self.children['bag'][0]
        }

        self.n_hc = 0
        self.redraw()

    def add_hero_card(self, hero_card):
        x = (self.GAP if self.n_hc == 0
             else 2*self.GAP + self.children['hero_card_0'][0].size[0])
        card_rect = pygame.Rect(self.BORDER_WIDTH + x,
                                self.BORDER_WIDTH + self.GAP,
                                hero_card.size[0],
                                hero_card.size[1])
        self.add_child('hero_card_%i' % self.n_hc, hero_card, card_rect)
        self.n_hc += 1
        self.redraw()
        for p in self.parents:
            p.redraw_child(self)

    def on_click(self):
        """
        Switch to the next panel (controlled by the parent LeftPanelGroup)
        :return:
        """
        self.left_panel_group.increment_state()







