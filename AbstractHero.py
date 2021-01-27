from AbstractPower import AbstractPower
from TargetingInfo import TargetingInfo
import random
from Reward import Reward
from Artifact import Artifact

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

    def move(self, die):
        roll = die.set_to if die.set_to is not None else random.randint(1, 6)
        move_range = range(0, self.MOVES[roll-1] + 1)
        target_info = TargetingInfo(self.position, move_range, linear=False,
                                   los=False, target_type=type(None), wrap=True)
        destination = self.ui.prompt_target(target_info)

        origin = self.position
        self.position = destination

        board = self.master.board
        board.update(origin, None)
        board.update(destination, self)
        self.ui.display_move(self, origin, destination)
        return True

    def search(self, die):

        # TODO: implement for crowns
        target_info = TargetingInfo(self.position, [0, 1], linear=False, los=True,
                                    target_type=Artifact)
        target = self.ui.prompt_target(target_info)
        if target is None:
            self.ui.display_no_targets('SEARCH')
            return False

        roll = die.set_to if die.set_to is not None else random.randint(1, 6)
        success = roll >= self.BLUE
        artifact = self.master.board.entities[target]
        self.ui.display_search(roll, success, artifact)
        if success:
            self.player.add_artifact(artifact)
            self.master.board.update(target, None)
        return True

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
            self.ui.display_no_targets('ATTACK')
            return False

        enemy = self.master.board.entities[target]

        # Perform the roll
        roll = die.set_to if die.set_to is not None else random.randint(1, 6)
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
        return True

    def minor_power(self, die):
        """
        Subclasses must implement this method
        """
        pass

    def major_power(self):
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

