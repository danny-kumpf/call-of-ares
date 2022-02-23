from call_of_ares.graphics.StateManager import StateManager
import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.menus.MainMenu import MainMenu
from call_of_ares.graphics.menus.NewSingleplayerGame import NewSingleplayerGame
from call_of_ares.graphics.menus.JoinMultiplayerGame import JoinMultiplayerGame
import subprocess
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class GameMenu(StateManager):
    def __init__(self, launcher):
        # display = pygame.display.set_mode(gc.SCREEN_SIZE_PX)
        super().__init__(size=gc.SCREEN_SIZE_PX)
        # self.image = display
        self.launcher = launcher
        self.main_menu = MainMenu(self)
        self.add_state("main_menu", self.main_menu)
        self.new_sp_game = NewSingleplayerGame(self)
        self.add_state("new_sp_game", self.new_sp_game)
        self.join_mp_game = JoinMultiplayerGame(self)
        self.add_state("join_mp_game", self.join_mp_game)
        self.redraw()

        # Start the menu music
        pygame.mixer.music.load(
            os.path.join("graphics", "sounds", "Chamber-of-Jewels.mp3"))
        pygame.mixer.music.set_volume(0.02)
        pygame.mixer.music.play(-1)  # -1 loops indefinitely

        self.menu_select = pygame.mixer.Sound(
            os.path.join("graphics",
                         "sounds",
                         "397599__nightflame__menu-fx-02.wav"))

    # def redraw(self):
    #     """
    #     Same as super()'s redraw, except that we have to display.update(), and
    #     we don't need to worry about parents
    #     """
    #     self.draw_at(self.children.graphics.index(self.active))
    #     pygame.display.update()

    def new_singleplayer_game(self):
        self.switch_to_state("new_sp_game")

    def join_multiplayer_game(self):
        self.switch_to_state("join_mp_game")

    def back(self):
        # TODO: Probably we should hardcode the place where Back should take us
        #       for each state individually. Right now, Back cycles between the
        #       prev two states.
        self.switch_to_state(self.last_state_name)
