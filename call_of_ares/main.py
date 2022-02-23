from call_of_ares.GameLauncher import GameLauncher
import time
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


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
