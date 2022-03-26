from call_of_ares.GameLauncher import GameLauncher
import time
import ctypes
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


if __name__ == "__main__":

    # Allow the window to be true to the given pixel size, even on
    # different-sized displays
    ctypes.windll.user32.SetProcessDPIAware()

    # Start pygame
    pygame.init()
    pygame.fastevent.init()
    pygame.display.set_caption('Call of Ares')

    # Create the game launcher, which is our interface to the menu and game
    launcher = GameLauncher()

    exited = False
    while not exited:
        if launcher.is_game_running:
            launcher.game.grm.board.update_turn_timer()

        # Run the event loop so pygame doesnt crash. Note: This loop CANNOT be
        # allowed to hang. It must execute quickly. If any on_click function
        # is going to stall and wait for user input, it had better process the
        # fastevent queue iteslf.

        # TODO(?) I don't know why, but having this sleep in here *speeds up*
        #         the game execution by a SIGNIFICANT factor. Like 10x. As far
        #         as I can tell, the value in the sleep can be anything small.
        time.sleep(0.01)

        for event in pygame.fastevent.get():
            if event.type == pygame.QUIT:
                exited = True
                break

            # Handle clicks, mouse movement, keyboard, etc
            launcher.handle_event(event)

        if len(launcher.delayed_on_click_effects) > 0:
            launcher.delayed_on_click_effects.popleft()()
