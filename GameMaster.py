from Blessing import Blessing
from UserInterface import UserInterface
from DiceRequest import  DiceRequest
from Player import Player
from Board import Board
from artifacts.DrawAndSet import DrawAndSet
from Consumable import Consumable
import random

class GameMaster:
    """
    Handles the overall flow of the game
    """
    def __init__(self):
        self.ui = UserInterface(self)
        self.board = Board(self, 6)
        self.end = False
        self.artifact_deck = (
                [DrawAndSet(self, self.ui, None)] * 2
        )
        self.board.add_all_artifacts()

        self.players = {}
        self.player_list = []
        self.active_player = None
        self.available_dice = {
            'WHITE': 10,
            'BLUE': 10,
            'RED': 10,
            'YELLOW': 10,
            'GREEN': 10,
            'PINK': 10,
        }
        self.prices = {
            'WHITE': 0,
            'BLUE': 1,
            'RED': 3,
            'YELLOW': 5,
            'GREEN': 7,
            'PINK': 9,
        }
        self.available_blessings = [
            Blessing(), Blessing(), Blessing(), Blessing()]


        self.possible_blessings = [

        ]

        self.player_actions = {
            0: self.select_a_die,
            1: self.select_a_consumable,
            2: self.purchase_dice
        }

        # TODO: Maybe dropdown should just display all the "normal" useages
        self.dice_actions = {
            0: self.use_die_normally,
            1: self.use_a_consumable,
            2: self.use_as_move
        }
        self.player_idx = 0

        # Currently selected items
        self.die = None
        self.consumable = None
        self.hero = None
        self.target = None

    def add_player(self, name):
        self.players[name] = Player(name=name, ui=self.ui, master=self)
        self.player_list.append(self.players[name])

    def add_hero(self, player, hero):
        self.players[player].add_hero(hero)
        self.board.update(hero.position, hero)

    def execute_one_turn(self):
        """
        Execute a single turn by a single player. This function is called in a
        loop by main() until the game ends.
        """
        # Switch players
        self.active_player = self.player_list[self.player_idx]
        self.active_player.start_turn()
        self.ui.display_turn_start()

        # Prompt with Player Actions - this starts a long chain of function
        # calls, depending on the action
        while self.active_player.has_actions:
            consumable = self.ui.prompt_player_action()
            if consumable is not None:
                consumable.use()
            else:
                self.purchase_dice()

        # Increment to next player
        self.player_idx += 1

    def select_a_die(self):
        self.die = self.ui.prompt_dice_selection(
            DiceRequest(dice=self.active_player.drawn))
        action = self.ui.prompt_dice_action(self.die)
        self.dice_actions[action]()

    def use_die_normally(self):
        hero = self.ui.prompt_hero()
        resolved = False
        if self.die == 'WHITE':
            resolved = hero.move()
        elif self.die == 'BLUE':
            # custom prompt for blue dice?
            resolved = hero.search()
        elif self.die == 'RED':
            resolved = hero.attack()
        elif self.die == 'YELLOW':
            resolved = hero.minor_power()
        elif self.die == 'GREEN':
            resolved = hero.major_power()
        elif self.die == 'PINK':
            # custom prompt for pink dice?
            pass

        if resolved:
            self.active_player.drawn.remove(self.die)

    def use_as_move(self):
        """
        Use the currently selected die to Move
        :return:
        """
        self.active_player.drawn.remove(self.die)
        hero = self.ui.prompt_hero()
        hero.move()

    def select_a_consumable(self):
        consumable = self.ui.prompt_consumable_selection()
        if consumable is not None:
            consumable.use()
        else:
            self.ui.display_no_targets('USE_CONSUMABLE')

    def use_a_consumable(self):
        print('** Not implemented')

    def purchase_dice(self):
        print('** Not implemented')

    def create_artifact(self):
        idx = random.randrange(len(self.artifact_deck))
        artifact = self.artifact_deck.pop(idx)
        return artifact

