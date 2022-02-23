from call_of_ares.graphics.StateManager import StateManager
import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.menus.GameMenu import GameMenu
from call_of_ares.GameMaster import GameMaster
import pygame
import time
import threading


class GameLauncher(StateManager):
    """
    Handles the switches between the menu, and the game itself. This is the
    highest-up class that gets instantiated directly from main
    """

    def __init__(self):
        display = pygame.display.set_mode(gc.SCREEN_SIZE_PX)
        super().__init__(gc.SCREEN_SIZE_PX)
        self.image = display
        self.menu = GameMenu(self)
        self.add_state("menu", self.menu)
        self.redraw()
        self.game_is_going = False
        self.game = None
        self.game_thread = None

    def start_game(self, args):
        self.game = GameMaster(args)
        self.add_state('game', self.game.grm)
        self.switch_to_state('game')
        self.game_is_going = True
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
                and (not self.game_is_going
                     or self.game.playback_mode == 'LIVE')
            ):
                graphic_list[0].on_click()

            # Also post the click to the game's event queue so that the prompts
            # can grab the user input from there.
            if self.game_is_going and (self.game.mode == "SINGLEPLAYER"
                                       or self.game.is_our_turn):
                self.game.post_event(event)

        elif event.type == pygame.MOUSEMOTION and self.game_is_going:
            self.game.grm.on_hover(event.pos)


if __name__ == "__main__":
    # Start pygame
    pygame.init()
    pygame.fastevent.init()
    pygame.display.set_caption('Call of Ares')

    launcher = GameLauncher()

    exited = False

    while not exited:
        if launcher.game_is_going:
            launcher.game.grm.board.update_turn_timer()

        # Run the event loop so pygame doesnt crash. Note: This loop CANNOT be
        # allowed to hang. It must execute quickly. If any on_click function
        # is going to stall and wait for user input, it had better process the
        # fastevent queue iteslf.

        # TODO(?) I don't know why, but having this sleep in here *speeds up*
        #         the game execution by a SIGNIFICANT factor. Like 10x. As far
        #         as I can tell, the value in the sleep can be anything.
        time.sleep(0.001)

        for event in pygame.fastevent.get():

            if event.type == pygame.QUIT:
                exited = True
                break

            launcher.handle_event(event)

