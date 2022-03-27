from call_of_ares.graphics.generic.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class GuiElement(Graphical):
    """
    A Graphical object with on_click functionality. Supports:
    - playable sound when clicked
    - custom on_click function
    - enable/disable (graphic is grayed out and unclickable when disabled)
    """
    def __init__(self, size, **kwargs):
        super().__init__(size, **kwargs)
        self.click_sound = pygame.mixer.Sound(
            os.path.join("graphics",
                         "sounds",
                         "397599__nightflame__menu-fx-02.wav"))
        self.enabled = True
        self.muted = False
        self.on_click_fn = self.do_nothing

    def register_on_click_fn(self, on_click_fn_handle):
        self.on_click_fn = on_click_fn_handle

    def on_click(self):
        """
        If not enabled, do nothing. Otherwise, call the private
        _before_on_click() function, then the registered on_click_fn(), then
        the private _after_on_click() function
        :return:
        """
        if self.enabled:
            if not self.muted:
                self.click_sound.play()
            self._before_on_click()
            self.on_click_fn()
            self._after_on_click()

    def disable(self):
        if self.enabled:
            self.gray_out()
            self.enabled = False

    def enable(self):
        if not self.enabled:
            self.un_highlight()  # TODO: not exactly right. gray_out_layer?
            self.enabled = True

    def do_nothing(self):
        """
        Default on_click_fn handle, just does nothing.
        """
        pass

    def _before_on_click(self):
        """
        Allow the subclass to do whatever it wants right before
        self.on_click_fn() is called
        """
        pass

    def _after_on_click(self):
        """
        Allow the subclass to do whatever it wants right after
        self.on_click_fn() is called
        """
        pass
