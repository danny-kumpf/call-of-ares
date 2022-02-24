from call_of_ares.graphics.StateManager import StateManager
import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.menus.GameMenu import GameMenu
from call_of_ares.GameMaster import GameMaster
from call_of_ares.server_client.CommsMaster import CommsMaster
import pygame
import time
import threading
import ctypes


class GameLauncher(StateManager):
    """
    Handles the switches between the menu and the game itself. This is the
    highest-up class that gets instantiated directly from main.py
    """

    def __init__(self):
        display = pygame.display.set_mode(gc.SCREEN_SIZE_PX)
        super().__init__(gc.SCREEN_SIZE_PX)
        self.image = display
        self.menu = GameMenu(self)
        self.add_state("menu", self.menu)
        self.redraw()
        self.comms_master = CommsMaster(ip=None)  # TODO: non-default ip?
        self.is_game_running = False
        self.game = None
        self.game_thread = None

    def start_game(self, settings, log_to_load):
        self.game = GameMaster(settings, log_to_load, self.comms_master)
        self.add_state('game', self.game.grm)
        self.switch_to_state('game')
        self.is_game_running = True
        self.game_thread = threading.Thread(target=self.game.start_game,
                                            args=(),
                                            daemon=True)
        self.game_thread.start()

    def redraw(self):
        """
        Same as super()'s redraw, except that we have to display.update(), and
        we don't need to worry about parents
        """
        self.draw_at(self.children.graphics.index(self.active))
        pygame.display.update()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            graphic_list = self.get_clicked(event.pos)

            # The first on the list is the one that's "on top"
            if (len(graphic_list) > 0
                and hasattr(graphic_list[0], 'on_click')
                and (not self.is_game_running
                     or self.game.playback_mode == 'LIVE')
            ):
                graphic_list[0].on_click()

            # Also post the click to the game's event queue so that the prompts
            # can grab the user input from there.
            if self.is_game_running and (self.game.mode == "SINGLEPLAYER"
                                         or self.game.is_our_turn):
                self.game.post_event(event)

        elif event.type == pygame.MOUSEMOTION and self.is_game_running:
            self.game.grm.on_hover(event.pos)
