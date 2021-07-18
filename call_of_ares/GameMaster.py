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
import random
from datetime import datetime
import os
import time


class GameMaster:
    """
    Handles the overall flow of the game
    """

    def __init__(self, args):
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
        self.CENTER_CROWN_3P_POINTS = 5  # yay, hardcoded
        self.N_CROWNS_BEFORE_VT = 4
        self.MONEY_CARRYOVER = 999
        self.VICTORY_TOKENS_TO_END = 6

        # Handles socket comms
        self.comms_master = CommsMaster(self, args.ip)
        self.mode = self.comms_master.connect(args.singleplayer)
        self.is_our_turn = True  # Default to True for singleplayer mode

        # Handle members used for game logging and save/load
        self.SAVED_GAME_DIR = 'game_logs'
        self.start_time = datetime.now()
        self.input_idx = 0  # used in playback mode. index into input_log.

        # Set these defaults. set_playback_mode changes them.
        # TODO: game settings object? This function is doing too much
        self.save_name = None
        self.player_number = None
        self.input_log = []
        self.playback_mode = None
        self.seed = None
        self.TURN_TIMER = args.timer
        self.N_PLAYERS = 4 if args.players is None else args.players
        self.set_playback_mode(args)

        random.seed(self.seed)  # sets globally.

        # Player board colors and start zones
        self.PLAYER_COLORS = ['RED', 'GREEN', 'BLUE', 'BLACK']

        # Create the board
        self.CENTER_MONEY_RADIUS = self.N_PLAYERS  # by coincidence
        self.board = Board(self)

        # from call_of_ares.graphics.conversions import Coordinate
        # a = Coordinate.from_hex((0, 1))
        # b = Coordinate.from_hex((-4, 0))
        # print('Should be False: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((-4, 2))
        # b = Coordinate.from_hex((-3, 0))
        # print('Should be True: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((-1, 1))
        # b = Coordinate.from_hex((1, 0))
        # print('Should be True: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((-1, 2))
        # b = Coordinate.from_hex((-2, 4))
        # print('Should be True: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((2, 0))
        # b = Coordinate.from_hex((4, -4))
        # print('Should be True: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((2, 2))
        # b = Coordinate.from_hex((4, -2))
        # print('Should be True: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((-1, 2))
        # b = Coordinate.from_hex((-2, 3))
        # print('Should be False: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((3, -3))
        # b = Coordinate.from_hex((1, -2))
        # print('Should be False: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((1, 0))
        # b = Coordinate.from_hex((3, -1))
        # print('Should be False: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((3, -1))
        # b = Coordinate.from_hex((1, 0))
        # print('Should be False: %s' % self.board.has_los(a, b))
        #
        # a = Coordinate.from_hex((0, 1))
        # b = Coordinate.from_hex((-4, 0))
        # print('Should be False: %s' % self.board.has_los(a, b))

        self.resolving = []
        self.round = 1

        self.grm = GraphicsMaster(self)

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

        self.winner = None
        self.game_end = False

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
        if self.N_PLAYERS == 4:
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
                + [ModifyWhiteRedOrBlue(self) for i in range(2)]
                + [ModifyMoveSearchOrAttack(self) for i in range(2)]
                + [DicePurchaseDiscount(self) for i in range(2)]
                + [GainMoney(self) for i in range(2)]
                + [CycleDie(self) for i in range(2)]
                + [MoveOne(self) for i in range(2)]
                + [AnyDieAsAttack(self) for i in range(1)]
                + [AnyDieAsSearch(self) for i in range(1)]
                + [RedAsYellow(self) for i in range(1)]
                + [BlueAsYellow(self) for i in range(1)]
                + [YellowAsWild(self) for i in range(2)]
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

        self.players = {}
        self.player_list = []
        self.active_player = None

        self.player_idx = -1  # increments to zero in next_player()

        self.turn_start = None

    def set_playback_mode(self, args):
        """
        Sets self.seed, self.save_name, self.input_log, self.playback_mode,
        and self.player_number
        Behavior is different depending on singleplayer vs multiplayer
        :return:
        """
        if self.mode == 'MULTIPLAYER':
            self.player_number = self.comms_master.player_number
            self.seed = self.comms_master.seed
            self.TURN_TIMER = self.comms_master.turn_timer
            self.N_PLAYERS = self.comms_master.n_players
            if self.comms_master.input_log is not None:
                self.input_log = self.comms_master.input_log
                self.playback_mode = 'PLAYBACK'
            else:
                self.playback_mode = 'LIVE'
        else:
            if args.load is not None:
                self.load(args.load)
            else:
                self.seed = self.start_time.timestamp()
                self.playback_mode = 'LIVE'

    def save(self):
        if self.save_name is None:
            time_str = self.start_time.strftime('%Y_%m_%d_%H_%M_%S')
            names_str = '_'.join([p.NAME for p in self.player_list])
            self.save_name = os.path.join(
                self.SAVED_GAME_DIR,
                '%s_%s.txt' % (names_str, time_str)
            )

        if not os.path.isdir(self.SAVED_GAME_DIR):
            os.mkdir(self.SAVED_GAME_DIR)
        f = open(self.save_name, 'w')
        write_str = 'Seed: %s\n%s' % (self.seed, ','.join(self.input_log))
        f.write(write_str)
        f.close()

    def load(self, load_name):
        load_file = load_name if '.txt' in load_name else '%s.txt' % load_name
        self.save_name = os.path.join(self.SAVED_GAME_DIR, load_file)
        f = open(self.save_name, 'r')
        lines = f.readlines()
        f.close()
        self.seed = float(lines[0].split()[1])
        self.input_log = lines[1].split(',')
        self.playback_mode = 'PLAYBACK'

    def load_from_server(self):
        self.seed = self.comms_master.seed
        self.input_log = self.comms_master.input_log
        self.playback_mode = 'PLAYBACK'

    def add_player(self, name):
        n_players_so_far = len(self.player_list)
        self.players[name] = Player(
            name=name,
            ui=self.ui,
            master=self,
            color=self.PLAYER_COLORS[n_players_so_far],
            start_zone=self.board.START_ZONES[self.N_PLAYERS][n_players_so_far],
            index=n_players_so_far
        )
        self.player_list.append(self.players[name])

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
        self.ui.display_start_message()
        if not test:
            # This is a real game, not a test game. Add players and draft heroes

            # Wait until all players are connected
            if self.mode == 'MULTIPLAYER':
                self.comms_master.wait_for_players()
            else:
                self.ui.display_singleplayer()

            # Have the players name themselves
            self.get_player_names()

            # Create crowns and show the board. Need all players before calling
            self.board.add_all_crowns()
            self.grm.update()

            # Have the players draft heroes
            self.draft_heroes()

            # Have the players place their heroes in their start locations
            self.spawn_all_heroes()

        else:
            # This is a test game. Assume all heroes are added already.
            self.board.add_all_crowns()  # need all players before calling
            self.grm.update()

        # Display available blessings
        self.refresh_blessings()

        # Have every player draw their first set of dice
        for player in self.player_list:
            player.draw_dice(4)

        # Get the first player
        self.player_idx = -1
        self.activate_next_player()

        # Perform the game loop
        while not self.game_end:
            self.execute_one_round()

        self.determine_winner()
        self.ui.display_game_end()

        # Just continue indefinitely after the official end, because why not.
        while True:
            self.execute_one_round()

    def get_player_names(self):
        # Get four player names
        self.player_idx = -1
        for i in range(self.N_PLAYERS):
            self.select_next_player()
            name = self.ui.prompt_player_name(i+1)
            self.add_player(name)

    def draft_heroes(self):
        self.grm.add_hero_draft()
        self.player_idx = -1
        snake_draft = (list(range(self.N_PLAYERS))
                       + list(range(self.N_PLAYERS-1, -1, -1)))
        for i in snake_draft:
            self.select_next_player(incr_round=False, idx=i)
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
        self.grm.remove_hero_draft()

    def spawn_all_heroes(self):
        self.player_idx = -1
        for i in range(self.N_PLAYERS):
            self.select_next_player()
            self.player_list[self.player_idx].spawn_heroes()

    def select_next_player(self, incr_round=False, idx=None):
        """
        Maintain the invariant that self.player_idx should be the index into
        self.player_list for the player who is acting; and that self.is_our_turn
        should be True whenever this client is acting.
        :param incr_round:
            True if we want the player selection to cause the game round to
            increment. Things like hero draft don't increment the round.
        :return:
        """
        if idx is None:
            self.player_idx += 1
            if self.player_idx >= self.N_PLAYERS:
                self.player_idx = 0
                if incr_round:
                    self.round += 1
        else:
            self.player_idx = idx
        if self.player_idx < len(self.player_list):
            self.active_player = self.player_list[self.player_idx]

        if self.mode == 'MULTIPLAYER':
            self.is_our_turn = self.player_idx == (self.player_number - 1)

        self.grm.update()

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
                self.active_player.end_turn()
                break

            action.use()
            if self.playback_mode == 'LIVE':
                self.save()

        # Increment to next player
        self.activate_next_player()

    def activate_next_player(self):
        self.select_next_player(incr_round=True)
        self.turn_start = time.time()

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
        for pdx in range(self.N_PLAYERS):
            player = self.player_list[pdx]
            start_zone = self.board.START_ZONES[self.N_PLAYERS][pdx]
            points = self.CROWN_POINTS[self.N_PLAYERS][
                min(self.board.wrap_distance(start_zone[0], tile),
                    self.board.wrap_distance(start_zone[1], tile))
            ]
            if tile == (0, 0) and self.N_PLAYERS == 3:  # TODO, kinda hacky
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
            # validated_input = self.ui.prompt_action(transformed,
            #                                         cancel_effect)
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

    def turn_time_remaining(self):
        """
        Return the time remaining in the current turn, in seconds. A negative
        value indicates that the turn has elapsed.
        :return:
        """
        if self.TURN_TIMER is not None and self.turn_start is not None:
            return self.TURN_TIMER - (time.time() - self.turn_start)
        else:
            return None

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
