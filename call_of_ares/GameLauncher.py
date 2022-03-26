from call_of_ares.graphics.StateManager import StateManager
import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.menus.GameMenu import GameMenu
from call_of_ares.GameMaster import GameMaster
from call_of_ares.server_client.CommsMaster import CommsMaster
from call_of_ares.graphics.generic.BoxParagraph import BoxParagraph
import pygame
import threading
import os
from collections import deque


class GameLauncher(StateManager):
    """
    Handles the switches between the menu and the game itself. This is the
    highest-up class that gets instantiated directly from main.py
    """

    def __init__(self):
        display = pygame.display.set_mode(gc.SCREEN_SIZE_PX)
        super().__init__(gc.SCREEN_SIZE_PX)
        self.image = display
        self.comms_master = CommsMaster(ip=None)
        self.menu = GameMenu(self)
        self.add_state("menu", self.menu)
        self.redraw()
        self.is_game_running = False
        self.game = None
        self.game_thread = None
        self.currently_hovered = None
        self.HOVER_BOX_SZ = (220, 150)

        # If an on_click function wants to return control back to the main loop,
        # but it wants to execute some function later (eg after a thread that
        # it just created finishes), then it will post the function handle here
        # into the queue.
        self.delayed_on_click_effects = deque()

        # Sounds
        self.game_start_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', '565127__unfa__ui-accept.flac'))

    def start_game(self, settings, log_to_load):
        print('\n[THREADS] Entering GameLauncher::start_game. N threads: %i'
              % (threading.active_count()))
        self.game = GameMaster(settings, log_to_load, self.comms_master)
        self.add_state('game', self.game.grm)
        self.switch_to_state('game')
        self.is_game_running = True
        self.game_thread = threading.Thread(target=self.game.start_game,
                                            args=(),
                                            daemon=True)
        self.game_thread.start()
        print('\n[THREADS] Started game_thread. N threads: %i' % (threading.active_count()))
        self.play_start_game_sound()
        pygame.mixer.music.stop()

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

        elif event.type == pygame.MOUSEMOTION:
            self.on_hover(event.pos)

    def on_hover(self, pos):
        """
        Given a mouse position, figure out if the mouse is over an object that
        has a hoverable description or hoverable displayed range.
        :param pos:
        :return:
        """
        graphics_list = self.get_clicked(pos)

        # Figure out if the click was on any hoverable object
        obj_to_hover = next(
            (g for g in graphics_list
             if (hasattr(g, 'get_description')
                 or hasattr(g.game_obj, 'get_description'))), None)
        if obj_to_hover is not None and not hasattr(obj_to_hover, 'get_description'):
            obj_to_hover = obj_to_hover.game_obj

        if obj_to_hover is not None and obj_to_hover is not self.currently_hovered:
            # Show anything we need to for this object
            if self.currently_hovered is not None:
                self.clear_hover()

            self.show_hover_box_for(obj_to_hover, pos)
            if self.is_game_running:
                self.game.grm.highlight_range_for(obj_to_hover)
            self.redraw()
            self.currently_hovered = obj_to_hover

        if obj_to_hover is None and self.currently_hovered is not None:
            self.clear_hover()

    def clear_hover(self):
        self.currently_hovered = None
        self.is_highlighted = False
        self.highlight_layer.fill((0, 0, 0, 0))
        if self.is_game_running:
            self.game.grm.clear_displayed_range()
        self.redraw()

    def show_hover_box_for(self, obj, pos):
        """
        Create a text box with the object description, and blit it onto the
        highlight layer. Does NOT redraw/update the canvas.

        :param obj:
            Game object that the player is hovering over
        :param pos:
            Position of the player's mouse
        :return:
            Sets self.currently_hovered and self.is_highlighted
        """
        text_box = BoxParagraph(
            size=self.HOVER_BOX_SZ,
            color=gc.WHITE,
            text=obj.get_description(),
            text_sz=15,
            text_clr=gc.BLACK
        )
        blit_pos = list(pos)
        if blit_pos[0] + self.HOVER_BOX_SZ[0] > self.size[0]:
            blit_pos[0] -= self.HOVER_BOX_SZ[0]
        if blit_pos[1] + self.HOVER_BOX_SZ[1] > self.size[1]:
            blit_pos[1] -= self.HOVER_BOX_SZ[1]
        self.highlight_layer.blit(text_box.image, tuple(blit_pos))
        self.is_highlighted = True

    def play_start_game_sound(self):
        pygame.mixer.Sound.play(self.game_start_sound)