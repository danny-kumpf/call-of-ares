from call_of_ares.graphics.TwoColorOutlinedBox import TwoColorOutlinedBox
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.BoxWithImage import BoxWithImage
from call_of_ares.graphics.BoxArray import BoxArray
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class DiceUpgradeIcon(BoxArray):
    """
    Outlined box with an icon on the left and text on the right
    """
    def __init__(self, grm, game_obj):
        super().__init__(
            grm,
            size=(60, 35),
            dimensions=(2, 1),
            color=(150, 150, 150),
            border_w=2,
            gap=3
        )
        self.game_obj = game_obj
        inner_sz = self.bounding_rects[0][0][2:]

        die_icon = TwoColorOutlinedBox(
            self.grm,
            size=inner_sz,
            left_color=gc.DICE_COLORS[self.game_obj.FROM],
            right_color=gc.DICE_COLORS[self.game_obj.INTO],
            border_w=2)
        self.add(die_icon, 0, 0, 'die')

        price = BoxWithText(
            self.grm,
            size=inner_sz,
            color=self.BOX_BKG_CLR,
            border_clr=self.BOX_BKG_CLR,  # invisible
            text='$%i' % self.game_obj.get_cost(),
            text_sz=inner_sz[1]-5,
            text_clr=(0, 0, 0),
            border_w=1
        )
        self.add(price, 1, 0, 'price')

    def update_cost(self):
        """
        Set the text of the price box to be equal to the game object's cost
        :return:
        """
        self.children['price'][0].set_text('$%i' % self.game_obj.get_cost())

    def get_clicked(self, pos, **kwargs):
        return [self.game_obj]
