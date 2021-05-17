from call_of_ares.graphics.OutlinedBox import OutlinedBox
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.BoxWithImage import BoxWithImage
from call_of_ares.graphics.BoxContainer import BoxContainer
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class DicePurchaseIcon(BoxContainer):
    """
    Outlined box with an icon on the left and text on the right
    """
    def __init__(self, grm, game_obj):
        X_ORIENT = 0
        super().__init__(
            grm,
            size=(50, 25),
            orientation=X_ORIENT,
            color=(150, 150, 150),
            border_w=2,
            gap=1
        )
        self.game_obj = game_obj

        self.COLOR_DICT = {
            'WHITE': (255, 255, 255),
            'BLUE': (0, 25, 255),
            'RED': (255, 0, 25),
            'YELLOW': (255, 255, 0),
            'GREEN': (0, 169, 51),
            'PINK': (211, 0, 151)
        }

        inner_sz = (self.size[1] - 2*self.BORDER_WIDTH - 2*self.GAP,
                    self.size[1] - 2*self.BORDER_WIDTH - 2*self.GAP)

        die_icon = OutlinedBox(self.grm,
                               size=inner_sz,
                               color=self.COLOR_DICT[self.game_obj.NAME],
                               border_w=1)
        self.add(die_icon)

        price = BoxWithText(
            self.grm,
            size=inner_sz,
            color=self.BOX_BKG_CLR,
            border_clr=self.BOX_BKG_CLR,  # invisible
            text='$%i' % self.game_obj.get_cost(),
            text_sz=18,
            text_clr=(0, 0, 0),
            border_w=1
        )
        self.add(price)
