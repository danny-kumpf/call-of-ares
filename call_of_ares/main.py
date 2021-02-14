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


def main_game_thread():
    while not game.game_end:
        game.execute_one_round()
    print('Game Over')

if __name__=='__main__':

    # Start pygame
    pygame.init()

    # TODO: Use UI for this stuff to let the user set up unique games
    game = GameMaster()
    game.add_player('Alice')
    game.add_player('Bob')
    game.add_player('Charles')
    game.add_player('Dennis')
    game.add_hero('Alice', Viking(game, game.ui, game.players['Alice'], (0, 0, 0)))
    game.add_hero('Alice', Celt(game, game.ui, game.players['Alice'], (-1, 2, -1)))
    game.add_hero('Bob', Assyrian(game, game.ui, game.players['Bob'], (0, 4, -4)))
    game.add_hero('Bob', Centurion(game, game.ui, game.players['Bob'], (0, 1, -1)))
    game.add_hero('Charles', Mongol(game, game.ui, game.players['Charles'], (0, -1, 1)))
    game.add_hero('Charles', Spartan(game, game.ui, game.players['Charles'], (-1, 1, 0)))
    game.add_hero('Dennis', Templar(game, game.ui, game.players['Dennis'], (-1, 0, 1)))
    game.add_hero('Dennis', Aztec(game, game.ui, game.players['Dennis'], (-2, 2, 0)))
    game.start_game()

    game_thread = threading.Thread(target=main_game_thread, args=[])
    game_thread.start()
    exited = False
    while not exited:
        # Run the event loop so pygame doesnt crash
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exited = True
    pygame.quit()
    #sys.exit()
