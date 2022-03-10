from call_of_ares.graphics.generic.OutlinedBox import OutlinedBox
from call_of_ares.graphics.gui.GuiElement import GuiElement
import call_of_ares.graphics.graphics_constants as gc


class Checkbox(GuiElement, OutlinedBox):
    """
    An OutlinedBox that switches between red and green when clicked (in addition
    to allowing a custom on-click function)
    """
    def __init__(self, size, border_w=4, border_clr=gc.BLACK):
        super().__init__(size,
                         color=gc.RED,
                         border_w=border_w,
                         border_clr=border_clr)
        self.is_checked = False

    def _before_on_click(self):
        self.switch_state()

    def switch_state(self):
        if self.is_checked:
            self.change_bg_color_to(gc.RED)
        else:
            self.change_bg_color_to(gc.GREEN)
        self.is_checked = not self.is_checked
