from call_of_ares.graphics.generic.BoxWithText import BoxWithText
from call_of_ares.graphics.gui.GuiElement import GuiElement
import call_of_ares.graphics.graphics_constants as gc


class Button(GuiElement, BoxWithText):
    """
    A BoxWithText with GuiElement functionality
    """
    def __init__(self, size, bg_color, text, text_clr=gc.BLACK,
                 border_w=4, border_clr=gc.BLACK):
        text_sz = size[1] - 5
        super().__init__(size,
                         color=bg_color,
                         text=text,
                         text_sz=text_sz,
                         text_clr=text_clr,
                         border_w=border_w,
                         border_clr=border_clr)
