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
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


def main_game_thread(game, test):
    game.start_game(test)


if __name__ == '__main__':
    args = sys.argv
    if len(args) > 1 and '.txt' in args[1]:
        load_name = args[1]
    else:
        load_name = None

    if len(args) > 2:
        server_ip = args[2]
    else:
        server_ip = None

    test = False

    # Start pygame
    pygame.init()
    pygame.display.set_caption('Call of Ares')

    game = GameMaster(load_name, server_ip)  # connects to server here

    if test:
        # Create four players
        game.add_player('Alice')
        game.add_player('Bob')
        game.add_player('Charles')
        game.add_player('Dennis')

        # Create a bunch of living heroes with defined positions
        a1 = Mongol(game.players['Alice'], position=(0, 1, -1))
        a1.is_alive = True
        a2 = Centurion(game.players['Alice'], position=(-1, 2, -1))
        a2.is_alive = True
        b1 = Celt(game.players['Bob'], position=(-1, 3, -2))
        b1.is_alive = True
        b2 = Viking(game.players['Bob'], position=(0, 0, 0))
        b2.is_alive = True
        c1 = Mongol(game.players['Charles'], position=(0, -1, 1))
        c1.is_alive = True
        c2 = Spartan(game.players['Charles'], position=(-1, 1, 0))
        c2.is_alive = True
        d1 = Templar(game.players['Dennis'], position=(-1, 0, 1))
        d1.is_alive = True
        d2 = Aztec(game.players['Dennis'], position=(-2, 2, 0))
        d2.is_alive = True

        # Add the heroes to the game directly
        game.add_hero('Alice', a1)
        game.add_hero('Alice', a2)
        game.add_hero('Bob', b1)
        game.add_hero('Bob', b2)
        game.add_hero('Charles', c1)
        game.add_hero('Charles', c2)
        game.add_hero('Dennis', d1)
        game.add_hero('Dennis', d2)

    game_thread = threading.Thread(target=main_game_thread, args=(game, test))
    game_thread.start()
    exited = False
    while not exited:
        # Run the event loop so pygame doesnt crash
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exited = True
    pygame.quit()
    #sys.exit()
