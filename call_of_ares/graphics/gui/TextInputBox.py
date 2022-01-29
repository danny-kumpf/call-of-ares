from call_of_ares.graphics.generic.BoxWithText import BoxWithText
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import time


class TextInputBox(BoxWithText):
    """
    Click the box, type some text, hit Enter. The typed text will be displyed
    on the box. You can still register an *additional* on_click_fn to be called
    after the user hits Enter.
    """
    def __init__(self, game_menu, size, bg_color, default="", text_clr=gc.BLACK,
                 border_w=4, border_clr=gc.BLACK):
        self.game_menu = game_menu
        text_sz = size[1] - 5
        super().__init__(size, bg_color, default, text_sz, text_clr, border_w,
                         border_clr)
        self.on_click_fn = self.do_nothing
        self.validation_fn = self.return_true
        self.game_obj = self  # hack for now
        self.BEING_USED_CLR = gc.GREEN
        self.NORMAL_CLR = bg_color
        self.enabled = True

    def register_on_click_fn(self, on_click_fn_handle):
        self.on_click_fn = on_click_fn_handle

    def register_input_validation_fn(self, validation_fn_handle):
        self.validation_fn = validation_fn_handle

    def on_click(self):
        """
        1. Handles receipt and display of input text
        2. Calls the registered on_click_fn
        :return:
        """
        if self.enabled:
            self.game_menu.menu_select.play()
            orig_text = self.text

            # Change BG color to indicate that we're receiving input text
            #self.text = "|"
            self.change_bg_color_to(self.BEING_USED_CLR)  # calls self.set_text

            user_input = self.get_user_input()

            if self.validation_fn(user_input):
                self.set_text(user_input)
            else:
                self.set_text(orig_text)

            self.game_menu.menu_select.play()
            self.change_bg_color_to(self.NORMAL_CLR)
            self.on_click_fn()

    def do_nothing(self):
        pass

    def get_user_input(self):
        # Take control of the fastevent loop
        user_input = ""
        hit_enter = False
        while not hit_enter:
            for event in pygame.fastevent.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        hit_enter = True
                    elif event.key == pygame.K_BACKSPACE:
                        user_input = user_input[:-1]
                    else:
                        user_input += event.unicode
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    hit_enter = True
            if (user_input + self.cursor_pipe()) != self.text:
                self.set_text(user_input + self.cursor_pipe())
        return user_input

    def cursor_pipe(self):
        """
        Returns either "|" or " ", based on the system time. Used to blink the
        cursor pipe once every half second.
        """
        t = int(2*time.time())  # unixtime
        last_digit = t % 10
        if last_digit % 2 == 0:
            return "|"
        else:
            return " "

    def return_true(self, input):
        return True

    def disable(self):
        if self.enabled:
            self.gray_out()
            self.enabled = False

    def enable(self):
        if not self.enabled:
            self.un_highlight()
            self.enabled = True
