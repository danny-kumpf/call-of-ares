from call_of_ares.graphics.BoxWithText import BoxWithText
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class DieGraphic(BoxWithText):
    def __init__(self, game_obj):
        self.BOX_BKG_CLR = gc.DICE_COLORS[game_obj.NAME]
        self.TEXT_COLOR = ((255, 255, 255) if sum(self.BOX_BKG_CLR) < (3*255/2)
                           else (0, 0, 0))
        super().__init__(
            game_obj.master.grm,
            size=(50, 50),
            color=self.BOX_BKG_CLR,
            text='',
            text_sz=30,
            text_clr=self.TEXT_COLOR,
            border_w=3
        )
        self.game_obj = game_obj
