from Blessing import Blessing
from UserInterface import UserInterface
from DiceRequest import  DiceRequest
from Player import Player
from Board import Board
from artifacts.DrawAndSet import DrawAndSet
from blessings.TransmuteWhite import TransmuteWhite
from blessings.TransmuteBlue import TransmuteBlue
from blessings.TransmuteRed import TransmuteRed
from blessings.TransmuteYellow import TransmuteYellow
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
            [DrawAndSet(None) for i in range(20)]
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
        self.available_blessings = []

        self.blessing_deck = (
            [TransmuteWhite(None) for i in range(1)]
            + [TransmuteBlue(None) for i in range(1)]
            + [TransmuteRed(None) for i in range(5)]
            + [TransmuteYellow(None) for i in range(1)]
        )

        self.player_idx = 0
        self.refresh_blessings()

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
            action = self.ui.prompt_action(self.action_validity)
            if action is not None:
                action.use()
            else:
                self.purchase_dice()

        # Increment to next player
        self.refresh_blessings()
        self.player_idx += 1

    def purchase_dice(self):
        print('** Not implemented')
        # TODO: Should probably be an Action object

    def create_artifact(self):
        idx = random.randrange(len(self.artifact_deck))
        artifact = self.artifact_deck.pop(idx)
        return artifact

    def refresh_blessings(self):
        while len(self.available_blessings) < 4:
            idx = random.randrange(len(self.blessing_deck))
            self.available_blessings.append(self.blessing_deck.pop(idx))
        # TODO: what if we're out?

    def action_validity(self, action):
        return action.PHASE == 'PLAYER_ACTION'
