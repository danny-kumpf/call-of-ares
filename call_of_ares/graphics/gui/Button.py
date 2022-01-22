from call_of_ares.graphics.generic.BoxWithText import BoxWithText
import call_of_ares.graphics.graphics_constants as gc


class Button(BoxWithText):
    """
    A BoxWithText with an on_click function
    """
    def __init__(self, game_menu, size, bg_color, text, text_clr=gc.BLACK,
                 border_w=4, border_clr=gc.BLACK):
        text_sz = size[1] - 5
        super().__init__(size, bg_color, text, text_sz, text_clr, border_w,
                         border_clr)
        self.game_menu = game_menu
        self.on_click_fn = self.do_nothing
        self.game_obj = self  # hack for now for get_clicked(). need to refactor
        self.enabled = True

    def register_on_click_fn(self, on_click_fn_handle):
        self.on_click_fn = on_click_fn_handle

    def on_click(self):
        """
        Abstract function?
        :return:
        """
        if self.enabled:
            self.game_menu.menu_select.play()
            self.on_click_fn()

    def do_nothing(self):
        pass

    def disable(self):
        if self.enabled:
            self.gray_out()
            self.enabled = False

    def enable(self):
        if not self.enabled:
            self.un_highlight()
            self.enabled = True
