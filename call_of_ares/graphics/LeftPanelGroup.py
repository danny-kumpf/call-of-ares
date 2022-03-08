from call_of_ares.graphics.LeftPanelGraphic import LeftPanelGraphic
from call_of_ares.graphics.StateManager import StateManager
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LeftPanelGroup(StateManager):
    def __init__(self, size, graphics_master):
        super().__init__(size=size)
        self.grm = graphics_master
        self.master = self.grm.master
        for idx in range(self.master.settings.n_players):
            self.add_state('panel%i' % idx,
                           LeftPanelGraphic(self.grm, idx, self),
                           switch_to=False)

    # def on_click(self):
    #     self.increment_state()