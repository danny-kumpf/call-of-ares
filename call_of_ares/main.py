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
import pygame
import threading
import sys


def main_game_thread(game, test):
    game.start_game(test)

if __name__=='__main__':
    test = False

    # Start pygame
    pygame.init()

    # TODO: Use UI for this stuff to let the user set up unique games
    game = GameMaster()

    if test:
        # Create four players
        game.add_player('Alice')
        game.add_player('Bob')
        game.add_player('Charles')
        game.add_player('Dennis')

        # Create a bunch of living heroes with defined positions
        viking = Viking(game.players['Alice'], position=(0, 0, 0))
        viking.is_alive = True
        celt = Celt(game.players['Alice'], position=(-1, 2, -1))
        celt.is_alive = True
        assyrian = Assyrian(game.players['Bob'], position=(0, 4, -4))
        assyrian.is_alive = True
        centurion = Centurion(game.players['Bob'], position=(0, 1, -1))
        centurion.is_alive = True
        mongol = Mongol(game.players['Charles'], position=(0, -1, 1))
        mongol.is_alive = True
        spartan = Spartan(game.players['Charles'], position=(-1, 1, 0))
        spartan.is_alive = True
        templar = Templar(game.players['Dennis'], position=(-1, 0, 1))
        templar.is_alive = True
        aztec = Aztec(game.players['Dennis'], position=(-2, 2, 0))
        aztec.is_alive = True

        # Add the heroes to the game directly
        game.add_hero('Alice', viking)
        game.add_hero('Alice', celt)
        game.add_hero('Bob', assyrian)
        game.add_hero('Bob', centurion)
        game.add_hero('Charles', mongol)
        game.add_hero('Charles', spartan)
        game.add_hero('Dennis', templar)
        game.add_hero('Dennis', aztec)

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
