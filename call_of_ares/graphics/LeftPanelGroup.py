from call_of_ares.graphics.LabeledBox import LabeledBox
from call_of_ares.graphics.LeftPanelGraphic import LeftPanelGraphic
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGroup:
    """
    A container of LeftPanelGraphic, one for each player's tableu
    """
    def __init__(self, graphics_master):
        self.grm = graphics_master
        self.master = self.grm.master

        self.panels = []
        for idx in range(self.master.N_PLAYERS):
            self.panels.append(LeftPanelGraphic(self.grm, idx))
        self.active = self.panels[0]
        self.idx = 0

    def update_active_panel(self, idx):
        self.idx = idx
        self.active = self[self.idx]

    def increment_active_panel(self):
        self.idx += 1
        if self.idx >= self.master.N_PLAYERS:
            self.idx = 0
        self.active = self[self.idx]

    def __getitem__(self, idx):
        return self.panels[idx]
