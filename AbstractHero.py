from TargetingInfo import TargetingInfo
import random
from Reward import Reward
from Artifact import Artifact
from actions.Attack import Attack
from actions.Move import Move
from actions.Search import Search
from actions.MinorPower import MinorPower
from actions.MajorPower import MajorPower

class AbstractHero:
    """
    Abstract class representing a Hero
    """

    def __init__(self, master, ui, player, position):
        self.master = master
        self.ui = ui
        self.player = player

        self.BASE_HEALTH = None
        self.MOVES = (None,)*6
        self.RED = None
        self.BLUE = None
        self.YELLOW = None
        self.GREEN = None
        self.MINOR_POWER = None
        self.MAJOR_POWER = None

        self.health = self.BASE_HEALTH
        self.position = position
        self.is_alive = None

        self.actions = [
            Attack(self.player, self),
            Move(self.player, self),
            Search(self.player, self),
            MinorPower(self.player, self),
            MajorPower(self.player, self)
        ]

    def move(self, die=None, max_move=None):
        """

        :param die: Die to use for movement. None if max_move is supplied
        :param max_move: Number of squares to move. None if die is supplied
        :return:
        """
        if die is not None:
            roll = die.get_value()
            max_move = self.MOVES[roll]

        move_range = range(0, max_move + 1)
        target_info = TargetingInfo(self.position, move_range, linear=False,
                                    los=False, target_type=type(None), wrap=True)
        destination = self.ui.prompt_target(target_info)
        if destination is None:
            self.ui.display_no_targets('MOVE')
            return 0

        origin = self.position
        self.position = destination

        board = self.master.board
        board.update(origin, None)
        board.update(destination, self)
        self.ui.display_move(self, origin, destination)
        return 1

    def search(self, die):

        # TODO: implement for crowns
        target_info = TargetingInfo(self.position, [0, 1], linear=False, los=True,
                                    target_type=Artifact)
        target = self.ui.prompt_target(target_info)
        if target is None:
            self.ui.display_no_targets('SEARCH')
            return -1

        roll = die.get_value()
        success = roll >= self.BLUE
        artifact = self.master.board.entities[target]
        self.ui.display_search(roll, success, artifact)
        if success:
            self.player.add_artifact(artifact)
            self.master.board.update(target, None)
        return int(success)

    def attack(self, die, target_info=None, required_roll=None):
        """
        Perform a single attack roll, given the input targeting schema and
        required die roll.

        :param target_info:
        :param required_roll:
        :return:
        """

        if target_info is None:
            # Default RED die attack
            target_info = TargetingInfo(self.position, [1],
                                        linear=False,
                                        los=True,
                                        target_type=AbstractHero)
        if required_roll is None:
            required_roll = self.RED

        target = self.ui.prompt_target(target_info)
        if target is None:
            # TODO: maybe user just chose to cancel
            self.ui.display_no_targets('ATTACK')
            return -1

        enemy = self.master.board.entities[target]

        # Perform the roll
        roll = die.get_value()
        success = roll >= required_roll

        self.ui.display_attack(roll, success, enemy)
        if success:
            enemy.take_damage()

            # Handle the reward for this attack
            if not self.player.hit_this_turn:
                self.player.hit_this_turn = True
                reward = self.ui.prompt_reward()
            else:
                reward = Reward('MINOR')

            if isinstance(reward, Reward):
                self.player.add_minor_reward(reward)
            else:
                self.player.add_blessing(reward)

            self.ui.display_attack_reward(reward)
        return int(success)

    def minor_power(self, die):
        """
        Subclasses must implement this method
        """
        pass

    def major_power(self, die):
        """
        Subclasses must implement this method
        """
        pass

    def take_damage(self):
        self.health -= 1
        if self.health <= 0:
            self.pass_into_the_great_beyond()

    def pass_into_the_great_beyond(self):
        self.is_alive = False
        self.master.board.update(self.position, None)
        self.player.death_tokens += 1
        self.player.victory_points -= 2

