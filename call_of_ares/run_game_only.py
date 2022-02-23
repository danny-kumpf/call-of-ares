from call_of_ares.GameMaster import GameMaster
from call_of_ares.heroes.Aztec import Aztec
from call_of_ares.heroes.Assyrian import Assyrian
from call_of_ares.heroes.Templar import Templar
from call_of_ares.heroes.Celt import Celt
from call_of_ares.heroes.Viking import Viking
from call_of_ares.heroes.Spartan import Spartan
from call_of_ares.heroes.Egyptian import Egyptian
from call_of_ares.heroes.Samurai import Samurai
from call_of_ares.heroes.Centurion import Centurion
from call_of_ares.heroes.Mongol import Mongol
import threading
import sys
import os
import argparse
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import ctypes
import time

# Allow the window to be true to the given pixel size, even on different-sized
# displays
ctypes.windll.user32.SetProcessDPIAware()


def main_game_thread(game, test):
    game.start_game(test)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Start Call of Ares Client')
    parser.add_argument(
        '--ip',
        metavar='<ip>',
        type=str,
        help='Connect to a non-default public ip address (port 62714)')
    parser.add_argument(
        '--singleplayer',
        dest='singleplayer',
        action='store_true',
        help='Force singleplayer mode; do not try to connect to the server')
    parser.add_argument(
        '--load',
        metavar='<file>',
        type=str,
        help='(Single player only) Load the game log with the given file name'
             ' (from game_logs directory). Controlled by the server in'
             ' multiplayer mode')
    parser.add_argument(
        '--players',
        metavar='<int>',
        type=int,
        default=3,
        help='(Single player only) Number of players in the game. Default 3. '
             'Controlled by the server in multiplayer mode.')
    parser.add_argument(
        '--timer',
        metavar='<float>',
        type=float,
        help='(Single player only) Turn timer duration in seconds. Default is '
             'no timer. Controlled by the server in multiplayer mode')
    parser.add_argument(
        '--increment',
        metavar='<float>',
        type=float,
        default=3.0,
        help='(Single player only) How many seconds players gain after'
             ' succeeding a roll, failing a roll, or using a'
             ' blessing/token/artifact/altar. Default 3.0. Has no effect if'
             ' --timer arg not specified. Controlled by the server in'
             ' multiplayer mode.')
    parser.add_argument(
        '--grace',
        metavar='<float>',
        type=float,
        default=10.0,
        help='(Single player only) Grace period (in seconds) added to the clock'
             ' upon entering the dice shop, whether by choice or after a turn'
             ' timeout. Default 10.0. Has no effect if --timer arg not'
             ' specified. Controlled by the server in multiplayer mode.')
    parser.add_argument(
        '--p1_name',
        metavar='<str>',
        type=str,
        default='Player1',
        help='(Single player only) Name of player 1')
    parser.add_argument(
        '--p2_name',
        metavar='<str>',
        type=str,
        default='Player2',
        help='(Single player only) Name of player 2')
    parser.add_argument(
        '--p3_name',
        metavar='<str>',
        type=str,
        default="Player3",
        help='(Single player only) Name of player 3')
    parser.add_argument(
        '--p4_name',
        metavar='<str>',
        type=str,
        default='Player4',
        help='(Single player only) Name of player 4')
    args = parser.parse_args()
    parser.print_help()

    test = False

    # Start pygame
    pygame.init()
    pygame.fastevent.init()
    pygame.display.set_caption('Call of Ares')

    game = GameMaster(args)  # connects to server here

    if test:
        # Create players
        game.add_player('Alice')
        game.add_player('Bob')
        game.add_player('Charles')

        # Create a bunch of living heroes with defined positions
        a1 = Spartan(game)
        a1.is_alive = True
        a1.position = (0, 1)
        a2 = Celt(game)
        a2.is_alive = True
        a2.position = (-1, 2)
        a2.health = 1
        b1 = Spartan(game)
        b1.is_alive = True
        b1.position = (-1, 3)
        b2 = Mongol(game)
        b2.is_alive = True
        b2.health = 1
        b2.position = (1, -1)
        c1 = Samurai(game)
        c1.is_alive = True
        c1.position = (-1, 0)
        c2 = Viking(game)
        c2.is_alive = True
        c2.position = (-1, 1)

        # Add the heroes to the game directly
        game.add_hero('Alice', a1)
        game.add_hero('Alice', a2)
        game.add_hero('Bob', b1)
        game.add_hero('Bob', b2)
        game.add_hero('Charles', c1)
        game.add_hero('Charles', c2)

        # Add a fourth player if necessary
        if args.players != 3:
            game.add_player('Dennis')
            d1 = Assyrian(game)
            d1.is_alive = True
            d1.position = (-1, -1)
            d2 = Centurion(game)
            d2.is_alive = True
            d2.position = (1, 1)
            game.add_hero('Dennis', d1)
            game.add_hero('Dennis', d2)

    game_thread = threading.Thread(target=main_game_thread,
                                   args=(game, test),
                                   daemon=True)
    game_thread.start()
    exited = False

    while not exited:
        game.grm.board.update_turn_timer()

        # Run the event loop so pygame doesnt crash. Note: This loop CANNOT be
        # allowed to hang. It must execute quickly.

        # TODO(?) I don't know why, but having this sleep in here *speeds up*
        #         the game execution by a SIGNIFICANT factor. Like 10x. As far
        #         as I can tell, the value in the sleep can be anything. Also,
        #         if this isn't here, the MOUSEBUTTONDOWN events get duplicated
        #         for some reason, and clicking once causes multiple on_clicks
        time.sleep(0.001)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                exited = True

            if event.type == pygame.MOUSEBUTTONDOWN:
                graphic_list = game.grm.get_clicked(event.pos)

                # The first on the list is the one that's "on top"
                if (len(graphic_list) > 0
                    and hasattr(graphic_list[0], 'on_click')
                    and game.playback_mode == 'LIVE'
                ):
                    graphic_list[0].on_click()

                # Also post the click to the fastevent queue so that the prompts
                # can grab the user input from there. Note: weird things happen
                # if we post these messages even when it's not our turn. I think
                # that's because we'd be posting them and then never popping
                # them back off. TODO: what happens if we post, then it becomes
                #                      not our turn before we pop?
                if game.mode == "SINGLEPLAYER" or game.is_our_turn:
                    print("before: %s" % pygame.event.peek(pygame.MOUSEBUTTONDOWN))
                    pygame.fastevent.post(event)
                    time.sleep(.01)
                    print("after: %s" % pygame.event.peek(pygame.MOUSEBUTTONDOWN))

                    #pass

            elif event.type == pygame.MOUSEMOTION:
                game.grm.on_hover(event.pos)

    pygame.quit()
    #game_thread.join()
    sys.exit()
