from call_of_ares.graphics.BoxWithText import BoxWithText
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class DieGraphic(BoxWithText):
    def __init__(self, game_obj):
        self.COLOR_DICT = {
            'WHITE': (255, 255, 255),
            'BLUE': (0, 25, 255),
            'RED': (255, 0, 25),
            'YELLOW': (255, 255, 0),
            'GREEN': (0, 169, 51),
            'PINK': (211, 0, 151)
        }
        self.BOX_BKG_CLR = self.COLOR_DICT[game_obj.NAME]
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
