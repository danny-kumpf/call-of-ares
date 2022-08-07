from call_of_ares.UserInterface import UserInterface
from call_of_ares.Player import Player
from call_of_ares.Board import Board
from call_of_ares.artifacts.GainMixedTokens import PlusOneAndMovement
from call_of_ares.artifacts.GainMixedTokens import PlusOneAndCycle
from call_of_ares.artifacts.GainMixedTokens import RerollAndMovement
from call_of_ares.artifacts.GainMixedTokens import RerollAndCycle
from call_of_ares.artifacts.GainMoneyArtifact import GainMoneyArtifact
from call_of_ares.artifacts.Flipper import Flipper
from call_of_ares.artifacts.RainOfFire import RainOfFireArtifact
from call_of_ares.artifacts.SprintOneHero import SprintOneHero
from call_of_ares.artifacts.AnyDieAsYellow import AnyDieAsYellow
from call_of_ares.blessings.AddOneAnyRoll import AddOneAnyRoll
from call_of_ares.blessings.CycleDie import CycleDie
from call_of_ares.blessings.GainMoney import GainMoney
from call_of_ares.blessings.DiceModifiersWithChoices import ModifyYellowGreenPink
from call_of_ares.blessings.DiceModifiersWithChoices import ModifyMajorMinorPowerRoll
from call_of_ares.blessings.DiceModifiersWithChoices import ModifyWhiteRedOrBlue
from call_of_ares.blessings.DiceModifiersWithChoices import ModifyMoveSearchOrAttack
from call_of_ares.blessings.DicePurchaseDiscount import DicePurchaseDiscount
from call_of_ares.blessings.RerollAnyDie import RerollAnyDie
from call_of_ares.blessings.MoveOne import MoveOne
from call_of_ares.blessings.TransmuterBlessing import AnyDieAsAttack
from call_of_ares.blessings.TransmuterBlessing import AnyDieAsSearch
from call_of_ares.blessings.TransmuterBlessing import BlueAsYellow
from call_of_ares.blessings.TransmuterBlessing import RedAsYellow
from call_of_ares.blessings.TransmuterBlessing import YellowAsWild
from call_of_ares.dice.WhiteDie import WhiteDie
from call_of_ares.dice.BlueDie import BlueDie
from call_of_ares.dice.RedDie import RedDie
from call_of_ares.dice.YellowDie import YellowDie
from call_of_ares.dice.GreenDie import GreenDie
from call_of_ares.dice.PinkDie import PinkDie
from call_of_ares.misc.Crown import Crown
from call_of_ares.altars.HealAltar import HealAltar
from call_of_ares.altars.TokenAltar import TokenAltar
from call_of_ares.altars.UpgradeAltar import UpgradeAltar
from call_of_ares.altars.DrawTwoAltar import DrawTwoAltar
from call_of_ares.altars.DoubleFlipper import DoubleFlipper
from call_of_ares.misc.Reward import Reward
from call_of_ares.graphics.GraphicsMaster import GraphicsMaster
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
from call_of_ares.server_client.CommsMaster import CommsMaster
from call_of_ares.misc.Timer import Timer
from call_of_ares.misc.GameLog import GameLog
from call_of_ares.misc.Settings import Settings
from call_of_ares.server_client.Message import Message
import call_of_ares.graphics.graphics_constants as gc
import random
from datetime import datetime
import os
import time
from collections import deque


class GameMaster:
    """
    Handles the overall flow of the game
    """

    def __init__(self, settings=None, log_to_load=None, comms_master=None):
        """
        Create the Call of Ares game instance. There are four types of games
        that can be created, controlled by the input arguments:
        SINGLEPLAYER vs MULTIPLAYER, and New Game vs Load Game
        :param settings:
            Settings object for a singleplayer game. Only used If log_to_load is
            None AND we're in singleplayer mode
        :param log_to_load:
            File path to a game log to load. If supplied, any passed-in settings
            will be overridden by those found in the log. Only relevant in
            singleplayer mode.
        :param comms_master:
            CommsMaster object, which should have already established a valid
            connection with the server by the time it is passed in here (unless
            this is singleplayer mode, in which case this arg is irrelevant)
        """
        # NOTE: The order of statements in this init matters, because various
        #       object instantiations require that the GameMaster has certain
        #       fields populated. This is unfortunate, bc these dependencies
        #       are not intuitive or documented anywhere, and it's possible that
        #       a circular dependency may crop up in the future. It's
        #       something I'd like to try to fix at some point.

        self.ui = UserInterface(self)

        # Constants
        # Maps [min path distance from the players' two start zones] to [the
        # number of points that crown is worth]
        self.CROWN_POINTS = {
            4: {
                5: 4,
                6: 4,  #5,
                7: 4,  #6,
                8: 4,  #7,
                11: 9,
                12: 10,
            },
            3: {
                4: 4,
                5: 4,  #4,
                6: 4,  #5,
                8: 4,  #6,
                11: 9,
            }
        }
        self.CENTER_CROWN_3P_POINTS = 5
        self.N_CROWNS_BEFORE_VT = 4
        self.MONEY_CARRYOVER = 999
        self.VICTORY_TOKENS_TO_END = 6

        # Handles socket comms
        self.comms_master = None
        self.mode = "SINGLEPLAYER"
        self.is_our_turn = True  # Default to True for singleplayer mode
        if comms_master is not None:
            self.comms_master = comms_master
            self.comms_master.link_with_game(self)
            self.mode = self.comms_master.mode

        # Handle members used for game logging and save/load
        self.SAVED_GAME_DIR = 'game_logs'
        self.input_idx = 0  # used in playback mode. index into game_log.

        # Set these defaults. set_playback_mode changes them.
        self.save_name = None
        self.player_number = None
        self.playback_mode = None

        # Set the Settings and GameLog objects, based on the inputs
        self.settings = Settings()
        self.game_log = GameLog(self.settings)
        self.set_settings_and_game_log(settings, log_to_load)

        if self.mode == "MULTIPLAYER":
            print("[MULTIPLAYER] This client is player %i; Player names: %s"
                  % (self.comms_master.player_number,
                     ','.join(self.settings.player_names)))

        # Creat the Timer object, using the settings
        self.timer = Timer(self,
                           self.settings.timer_on,
                           self.settings.sec_per_turn,
                           self.settings.increment,
                           self.settings.shop_incr)

        # Set the global random seed for all RNG calls
        random.seed(self.settings.seed)

        # Create the board
        self.CENTER_MONEY_RADIUS = self.settings.n_players  # by coincidence
        self.board = Board(self)

        # Create these variables before initializing the GraphicsMaster
        self.resolving = []
        self.round = 0
        self.player_list = []
        self.active_player = None
        self.player_idx = -1  # increments to zero in next_player()

        # Create the GraphicsMaster before adding players
        self.grm = GraphicsMaster(self)

        # Create the Player objects for each player in the game (requires the
        # Board to be instantiated, for suspicious reasons. And requires the
        # GraphicsMaster to be instantiated.)
        self.players = {}
        self.add_all_players()

        # Create stuff for the hero draft
        self.draftable_heroes = [
            Aztec(self),
            Assyrian(self),
            Templar(self),
            Celt(self),
            Viking(self),
            Spartan(self),
            Egyptian(self),
            Samurai(self),
            Centurion(self),
            Mongol(self),
        ]
        for h in self.draftable_heroes:
            h.link_draft_graphic()

        # Add artifacts to the board
        self.artifact_deck = (
            [PlusOneAndMovement(self) for i in range(5)]
            + [PlusOneAndCycle(self) for i in range(5)]
            + [RerollAndMovement(self) for i in range(5)]
            + [RerollAndCycle(self) for i in range(5)]
            + [Flipper(self) for i in range(7)]
            + [RainOfFireArtifact(self) for i in range(3)]
            + [GainMoneyArtifact(self) for i in range(4)]
            + [SprintOneHero(self) for i in range(3)]
            + [AnyDieAsYellow(self) for i in range(3)]
        )
        if self.settings.n_players == 4:
            self.artifact_deck = (self.artifact_deck
                                  + [PlusOneAndMovement(self) for i in range(1)]
                                  + [PlusOneAndCycle(self) for i in range(1)]
                                  + [RerollAndMovement(self) for i in range(1)]
                                  + [RerollAndCycle(self) for i in range(1)]
                                  + [Flipper(self) for i in range(1)]
                                  + [RainOfFireArtifact(self) for i in range(1)]
                                  + [GainMoneyArtifact(self) for i in range(1)]
                                  + [SprintOneHero(self) for i in range(1)])
        self.board.add_all_artifacts()

        # Compile the blessing deck and display available blessings
        self.blessing_deck = (
                [AddOneAnyRoll(self) for i in range(2)]
                + [RerollAnyDie(self) for i in range(2)]
                + [ModifyYellowGreenPink(self) for i in range(2)]
                + [ModifyMajorMinorPowerRoll(self) for i in range(2)]
                + [ModifyWhiteRedOrBlue(self) for i in range(1)]
                + [ModifyMoveSearchOrAttack(self) for i in range(1)]
                + [DicePurchaseDiscount(self) for i in range(2)]
                + [GainMoney(self) for i in range(2)]
                + [CycleDie(self) for i in range(2)]
                + [MoveOne(self) for i in range(2)]
                + [AnyDieAsAttack(self) for i in range(1)]
                + [AnyDieAsSearch(self) for i in range(1)]
                + [RedAsYellow(self) for i in range(1)]
                + [BlueAsYellow(self) for i in range(1)]
                + [YellowAsWild(self) for i in range(1)]
        )

        # TODO
        self.blessing_deck_early = (
                [AddOneAnyRoll(self) for i in range(2)]
                + [RerollAnyDie(self) for i in range(2)]
                + [ModifyMajorMinorPowerRoll(self) for i in range(1)]
                + [ModifyWhiteRedOrBlue(self) for i in range(1)]
                + [ModifyMoveSearchOrAttack(self) for i in range(1)]
                + [DicePurchaseDiscount(self) for i in range(2)]
                + [GainMoney(self) for i in range(2)]
                + [CycleDie(self) for i in range(2)]
                + [MoveOne(self) for i in range(1)]
                + [AnyDieAsAttack(self) for i in range(1)]
                + [AnyDieAsSearch(self) for i in range(1)]
                + [RedAsYellow(self) for i in range(1)]
                + [BlueAsYellow(self) for i in range(1)]
        )
        self.blessing_deck_late = (
                [AddOneAnyRoll(self) for i in range(2)]
                + [RerollAnyDie(self) for i in range(2)]
                + [ModifyYellowGreenPink(self) for i in range(2)]
                + [ModifyMajorMinorPowerRoll(self) for i in range(2)]
                + [CycleDie(self) for i in range(2)]
                + [MoveOne(self) for i in range(1)]
                + [RedAsYellow(self) for i in range(1)]
                + [BlueAsYellow(self) for i in range(1)]
                + [YellowAsWild(self) for i in range(1)]
        )

        self.available_blessings = []

        # Add altars to the board. Dont need a minor altar deck, as there's only
        # one type of minor altar
        self.major_altar_deck = [
            DoubleFlipper(self, None),
            DrawTwoAltar(self, None),
            TokenAltar(self, None),
            UpgradeAltar(self, None),
        ]
        self.board.add_all_altars()

        # Create crowns and show the board. Need all players before calling
        self.board.add_all_crowns()

        # Call this after all board.add_all_X to show them visibly
        self.grm.board.redraw_entities()

        self.winner = None
        self.game_end = False

        # Holds MOUSEBUTTONDOWN events that might be clicks on selectable things
        # during prompts. ui.begin_prompt clears it.
        self.event_queue = deque()

    def set_settings_and_game_log(self, settings, log_to_load):
        """
        Use the input arguments, and maybe the comms master, to set
        self.settings and self.game_log
        """
        if self.mode == "SINGLEPLAYER" and log_to_load is None:
            # Set the settings object directly from args. Create an empty game
            # log with these settings. LIVE mode.
            self.set_settings(settings)
            self.playback_mode = "LIVE"

        elif self.mode == "SINGLEPLAYER" and log_to_load is not None:
            # Input settings are irrelevant. Load the indicated game log, which
            # also sets self.settings
            self.load_game_log(log_to_load)
            self.playback_mode = 'PLAYBACK'

        elif self.mode == "MULTIPLAYER":
            # Get the settings and game log from the comms master. Both args
            # are irrelevant in this case.
            self.game_log = self.comms_master.game_log
            self.settings = self.comms_master.settings
            self.player_number = self.comms_master.player_number
            if self.comms_master.is_playback:
                self.playback_mode = "PLAYBACK"
            else:
                self.playback_mode = "LIVE"

    def set_settings(self, settings):
        """
        Set self.settings, and maintain dependency that game log should have
        the same settings
        """
        self.settings = settings
        self.game_log.settings = self.settings

    def save(self):
        if self.save_name is None:
            time_str = self.settings.start_time.strftime('%Y_%m_%d_%H_%M_%S')
            names_str = '_'.join([p.NAME for p in self.player_list])
            self.save_name = os.path.join(
                self.SAVED_GAME_DIR,
                '%s_%s.txt' % (names_str, time_str)
            )

        if not os.path.isdir(self.SAVED_GAME_DIR):
            os.mkdir(self.SAVED_GAME_DIR)

        self.game_log.write_to_file(self.save_name)

    def load_game_log(self, load_name):
        load_file = load_name if '.txt' in load_name else '%s.txt' % load_name
        self.save_name = os.path.join(self.SAVED_GAME_DIR, load_file)
        self.game_log.read_from_file(self.save_name)
        self.settings = self.game_log.settings

    def add_player(self, name):
        n_players_so_far = len(self.player_list)
        player = Player(
            name=name,
            ui=self.ui,
            master=self,
            color=gc.PLAYER_COLOR_NAMES[n_players_so_far],
            start_zone=self.board.START_ZONES[self.settings.n_players][n_players_so_far],
            index=n_players_so_far
        )
        self.players[name] = player
        self.player_list.append(player)

    def add_hero(self, player, hero):
        """
        Used for TESTING only. Normally we do the hero draft, and players place
        their heroes on their start locations. Here, for testing, we provide
        a way to add a pre-constructed hero to a predetermined tile.
        :param player:
        :param hero:
        :return:
        """
        self.players[player].add_hero(hero)
        self.board.add(hero.position, hero)

    def start_game(self, test=False):
        # Perform the game loop
        try:
            self.ui.display_start_message()
            if not test:
                # This is a real game, not a test game. Start with hero draft

                # Have the players draft heroes
                self.draft_heroes()

                # Have the players place their heroes in their start locations
                self.spawn_all_heroes()

            else:
                # TODO: test game... anything to do?
                pass

            # Display available blessings
            self.refresh_blessings()

            # Have every player draw their first set of dice
            for player in self.player_list:
                player.draw_dice(4)

            # Get the first player
            self.player_idx = self.settings.n_players - 1  # so that it wraps around
            self.activate_next_player()

            while not self.game_end:
                self.execute_one_round()

            self.determine_winner()
            self.ui.display_game_end()

            # Just continue indefinitely after the official end, because why not
            while True:
                self.execute_one_round()

        except:
            self.comms_master.client.close()  # sends ConnectionResetError
            raise

    def add_all_players(self):
        for i in range(self.settings.n_players):
            self.add_player(self.settings.player_names[i])

    def draft_heroes(self):
        self.grm.start_hero_draft()  # switch from board to draft

        snake_draft = (list(range(self.settings.n_players))
                       + list(range(self.settings.n_players-1, -1, -1)))
        for i in snake_draft:
            self.select_player_by_index(i)
            player = self.player_list[self.player_idx]
            validated_input = self.ui.prompt_from_list(
                self.draftable_heroes,
                'Available heroes (Drafting: %s):' % player.NAME,
                'Player %s: Select a hero' % player.NAME,
                cancel_effect='FORCE',
                to_string=(lambda x: x.NAME)
            )
            if validated_input is None:  # turn timed out
                validated_input = 0
            hero = self.draftable_heroes.pop(validated_input).__class__(self)
            player.add_hero(hero)

        self.grm.end_hero_draft()  # switch back to the board

    def spawn_all_heroes(self):
        self.player_idx = -1
        for i in range(self.settings.n_players):
            self.select_player_by_index(i)
            self.player_list[self.player_idx].spawn_heroes()

    def select_next_player(self):
        """
        Increment the player index and select that player. Index loops back
        around and increments the round if necessary.
        """
        self.player_idx += 1
        if self.player_idx >= self.settings.n_players:
            self.player_idx = 0
            self.round += 1
            self.game_log.set_round(self.round)
        self.select_player_by_index(self.player_idx)

    def select_player_by_index(self, idx):
        """
        Set [the player whose index is idx] to be the acting player. Does NOT
        increment the round; just sets a particular player to act.
        Maintain the invariant that self.player_idx should be the index into
        self.player_list for the player who is acting; and that self.is_our_turn
        should be True whenever this client is acting.
        :param idx:
        :return:
        """
        self.player_idx = idx
        self.active_player = self.player_list[self.player_idx]
        self.game_log.set_player(self.active_player.NAME)
        if self.mode == 'MULTIPLAYER':
            self.is_our_turn = self.player_idx == (self.player_number - 1)
        if self.grm.right_panel.state_name == 'board':
            self.grm.board.draw_active_player_outline()

    def execute_one_round(self):
        """
        Execute a single round, in which every player takes a turn. This
        function is called in a loop by main() until the game ends.
        """
        if self.round > 2:
            self.cycle_oldest_blessing()

        self.ui.display_round_start()
        round_num_now = self.round
        while self.round == round_num_now:
            self.execute_one_turn()
        self.game_end = True in [player.ends_game() for player in self.player_list]

    def execute_one_turn(self):
        """
        Execute a single turn by a single player. This function is called in a
        loop by execute_one_round() until the round ends.
        """
        # Start the current player's turn
        self.active_player.start_turn()

        # Prompt with Player Actions - this starts a long chain of function
        # calls, depending on the action
        while self.active_player.is_turn:
            action = self.get_action(self.active_player,
                                     self.action_validity,
                                     cancel_effect='FORCE')
            if action is None:  # turn timed out
                # Timeout while not in store. Force a switch to the store.
                self.active_player.purchase_dice.dont_allow_cancel()
                action = self.active_player.purchase_dice

                # Note: If we timeout while in the store, we'll immediately end
                #       turn. We won't end up here. So don't have to check that.

            action.use()
            if self.playback_mode == 'LIVE':
                self.save()

        # Increment to next player
        self.activate_next_player()

    def activate_next_player(self):
        self.select_next_player()
        self.timer.reset()

    def create_artifact(self, tile):
        idx = random.randrange(len(self.artifact_deck))
        artifact = self.artifact_deck.pop(idx)
        artifact.position = tile
        return artifact

    def create_crowns(self, tile):
        """
        Create a Crown for each player at this tile. Assign points based on
        the distance between the crown and the player's start zone.
        :param tile:
        :return:
        """
        crowns = []
        for pdx in range(self.settings.n_players):
            player = self.player_list[pdx]
            start_zone = self.board.START_ZONES[self.settings.n_players][pdx]
            points = self.CROWN_POINTS[self.settings.n_players][
                min(self.board.wrap_distance(start_zone[0], tile),
                    self.board.wrap_distance(start_zone[1], tile))
            ]
            if tile == (0, 0) and self.settings.n_players == 3:  # TODO, kinda hacky
                points = self.CENTER_CROWN_3P_POINTS
            crowns.append(Crown(player, points, tile))
        return crowns

    def create_major_altar(self, tile):
        idx = random.randrange(len(self.major_altar_deck))
        altar = self.major_altar_deck.pop(idx)
        altar.position = tile
        return altar

    def create_minor_altar(self, tile):
        return HealAltar(self, tile)

    def refresh_blessings(self):
        while len(self.available_blessings) < 4 and len(self.blessing_deck) > 0:
            idx = random.randrange(len(self.blessing_deck))
            blessing = self.blessing_deck.pop(idx)
            self.available_blessings.append(blessing)
            self.grm.add_available_blessing(blessing)
        self.ui.display_available_blessings()

    def cycle_oldest_blessing(self):
        # New blessings are APPENDED, so the earliest one is the first one
        if len(self.available_blessings) > 0 and len(self.blessing_deck) > 0:
            blessing = self.available_blessings.pop(0)
            self.grm.remove_available_blessing(blessing)
            self.refresh_blessings()
            self.blessing_deck.append(blessing)

    def get_action(self, player, validity_fn, cancel_effect=None, actions=None):
        """
        When an action needs the user to select another action to use, call this
        function.
        :param validity_fn:
        :return:
            None if there were no valid actions or if the user cancelled
            Otherwise, an Action object
        """
        if actions is None:
            valid_actions = player.get_valid_actions(validity_fn)
        else:
            valid_actions = actions

        transformed, originals = self.transform_actions(valid_actions)
        if len(transformed) == 0:
            action = None
        else:
            validated_input = self.ui.prompt_from_list(
                transformed,
                'Your available Actions',
                'Select an Action',
                cancel_effect=cancel_effect)
            action = (None if validated_input is None
                      else originals[validated_input])
        return action

    def get_target(self, targeting_info, cancel_effect=None):
        """
        When an action needs the user to select a board target, call this
        function.
        :param targeting_info:
        :return:
            None if there were no valid actions or if the user cancelled
            Otherwise, an Action object
        """
        valid_targets = self.board.get_valid_targets(targeting_info)
        if len(valid_targets) == 0:
            target = (None, None)
            self.ui.display_no_targets()
        else:
            validated_input = self.ui.prompt_target(valid_targets,
                                                    cancel_effect)
            target = ((None, None) if validated_input is None
                      else valid_targets[validated_input])
        return target

    def get_hero(self, player, validity_fn, cancel_effect=None):
        """
        When an action needs the user to select a hero, call this function.
        :param validity_fn: (functoin handle)
            Takes in a hero and returns whether that hero is valid to be
            selected for this action
        :return:
            None if there were no valid actions or if the user cancelled
            Otherwise, an Action object
        """
        valid_heroes = player.get_valid_heroes(validity_fn)
        if len(valid_heroes) == 0:
            hero = None
            self.ui.display_no_targets()
        else:
            validated_input = self.ui.prompt_hero(valid_heroes,
                                                  cancel_effect)
            hero = (None if validated_input is None
                    else valid_heroes[validated_input])
        return hero

    def get_reward(self):
        """
        Call this function to prompt the user for a reward when they make a
        successful hit
        :param palyer:
        :return:
            Die object, or None. Returns None if the user cancels, the turn
            times out, or there are no valid dice to select from
        """
        validated_input = self.ui.prompt_reward(self.available_blessings,
                                                cancel_effect='FORCE')
        if validated_input is None or validated_input == 0:
            reward = Reward('MINOR')
        else:
            reward = self.available_blessings[validated_input - 1]

        return reward

    def action_validity(self, action):
        return (action.PHASE == 'PLAYER_ACTION'
                and not action.is_restricted
                and (not hasattr(action, 'get_cost')
                     or action.get_cost() <= self.active_player.money))

    def transform_actions(self, action_list):
        """
        Create a new list of actions created by calling action.transform()
        on each action in action_list. This allows us to do things like
        returning the action's targets, or not showing an action if it has no
        targets. Returns a dict of [index of original action in action_list] :
        [list of transformed actions]
        """
        originals = []
        transformed = []
        for action in action_list:
            new_a = action.transform()
            for act in new_a:
                transformed.append(act)
                originals.append(action)
        return transformed, originals

    def determine_winner(self):
        max_pts = 0
        max_n_rewards = 0
        max_n_artifacts = 0
        for player in self.player_list:
            n_rewards = len(player.minor_rewards) + len(player.major_rewards)
            n_artifacts = len(player.artifacts) + len(player.used_artifacts)

            if player.victory_points > max_pts:
                self.winner = player
                max_pts = player.victory_points
                max_n_rewards = n_rewards
                max_n_artifacts = n_artifacts
            elif player.victory_points == max_pts:
                # First tie breaker: Number of rewards
                if n_rewards > max_n_rewards:
                    self.winner = player
                    max_n_rewards = n_rewards
                    max_n_artifacts = n_artifacts
                elif n_rewards == max_n_rewards:
                    # Second tie breaker: number of artifacts
                    if n_artifacts > max_n_artifacts:
                        self.winner = player
                        max_n_artifacts = n_artifacts
                    elif n_artifacts == max_n_artifacts:
                        # Sorry first player wins I guess
                        pass

    def items_are_hidden_for(self, player):
        return (self.mode == 'MULTIPLAYER'
                and player is not self.player_list[self.player_number-1])

    def add_resolving(self, action):
        """
        Mark the fact that this action is in the process of being resolved
        :param action:
        :return:
        """
        self.resolving.append(action)
        self.grm.display_resolving(action)

    def remove_resolving(self, action):
        if action in self.resolving:
            self.resolving.remove(action)
            self.grm.not_resolving(action)

    def post_event(self, event):
        self.event_queue.append(event)

    def generate_event(self):
        while len(self.event_queue) > 0:
            yield self.event_queue.popleft()

    def clear_events(self):
        self.event_queue.clear()

    def switch_only_minors(self):
        """
        In singleplayer, control the "Always take minors" checkbox for all
        players. In Multiplayer, only controls this option for the player whose
        client this is, and sends out a message to the server.
        TODO: make it per player in SP too?
        :return:
        """
        if self.mode == "SINGLEPLAYER":
            for p in self.player_list:
                p.only_minors = not p.only_minors
            message_str = "%s|%s" % ("all", self.round)
        else:
            my_player = self.player_list[self.player_number - 1]
            my_player.only_minors = not my_player.only_minors
            message_str = "%s|%s" % (my_player.NAME, self.round)
            self.comms_master.send_only_minors_update(message_str)
        self.game_log.append_input(
            Message("MINORS_CHECKBOX", message_str).serialize())

    def playback_switch_only_minors(self, message):
        """
        Switch the only_minors checkbox in playback mode, given the message
        from the input log.
        :param message:
        :return:
        """
        if self.mode == "MULTIPLAYER":
            player_name = message.content.split("|")[0]
            player = self.players[player_name]
            player.only_minors = not player.only_minors
            if player is self.player_list[self.player_number - 1]:
                self.grm.board.checkbox.checkbox.switch_state()
        else:
            for p in self.player_list:
                p.only_minors = not p.only_minors
            self.grm.board.checkbox.checkbox.switch_state()
