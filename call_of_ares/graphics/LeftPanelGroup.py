from call_of_ares.graphics.LeftPanelGraphic import LeftPanelGraphic
from call_of_ares.graphics.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGroup(Graphical):
    """
    A container of LeftPanelGraphic, one for each player's tableu
    """
    def __init__(self, graphics_master):
        super().__init__(graphics_master,
                         size=graphics_master.LEFT_PANEL_RECT[2:])
        self.grm = graphics_master
        self.master = self.grm.master

        for idx in range(self.master.N_PLAYERS):
            self.add_child('panel%i' % idx,
                           LeftPanelGraphic(self.grm, idx),
                           pygame.Rect(0, 0, self.size[0], self.size[1]))
        self.active = self.children.graphics[0]
        self.image = self.active.image
        self.idx = 0

    def update_active_panel(self, idx):
        self.idx = idx
        self.active = self[self.idx]
        self.image = self.active.image
        for p in self.parents:
            p.redraw_child(self)

    def increment_active_panel(self):
        self.idx += 1
        if self.idx >= self.master.N_PLAYERS:
            self.idx = 0
        self.active = self[self.idx]
        self.image = self.active.image
        for p in self.parents:
            p.redraw_child(self)

    def redraw_child(self, graphic):
        """
        When one of our panels updates, we don't need to do anything here. This
        class is just a container. We just need to notify the parent.
        :param graphic:
        :return:
        """
        if graphic == self.active and self.accepting_updates:  # TODO: is, ==
            self.image = self.active.image
            for p in self.parents:
                p.redraw_child(self)

    def __getitem__(self, idx):
        return self.children.graphics[idx]
