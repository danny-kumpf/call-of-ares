from call_of_ares.graphics.generic.Graphical import Graphical
from call_of_ares.graphics.generic.BoxWithText import BoxWithText
from call_of_ares.graphics.gui.Checkbox import Checkbox
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class LabeledCheckbox(Graphical):
    """
    Has a Checkbox and a BoxWithText (representing the label)
    """
    def __init__(self, size, label, text_clr=gc.BLACK,
                 bg_color=gc.LIGHT_GRAY, border_w=4, border_clr=gc.BLACK):
        super().__init__(size)

        checkbox_sz = (size[1], size[1])
        checkbox_rect = pygame.Rect(0, 0, checkbox_sz[0], checkbox_sz[1])
        self.checkbox = Checkbox(size=checkbox_sz,
                                 border_w=border_w,
                                 border_clr=border_clr)
        self.add_child('checkbox', self.checkbox, checkbox_rect)

        label_sz = (size[0] - size[1], size[1])  # dont be negative
        label_rect = pygame.Rect(checkbox_sz[0] - border_w,
                                 0,
                                 label_sz[0],
                                 label_sz[1])
        self.label = BoxWithText(size=label_sz,
                                 color=bg_color,
                                 text=label,
                                 text_sz=size[1] - 5,
                                 text_clr=text_clr,
                                 border_w=border_w,
                                 border_clr=border_clr)
        self.add_child('label', self.label, label_rect)
        self.redraw()

    def register_on_click_fn(self, on_click_fn_handle):
        self.checkbox.register_on_click_fn(on_click_fn_handle)
