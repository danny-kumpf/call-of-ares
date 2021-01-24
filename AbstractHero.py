from AbstractPower import AbstractPower
from TargetingInfo import TargetingInfo
import random
from Reward import Reward
from Artifact import Artifact

class AbstractHero:
    """
    Abstract class representing a Hero
    """

    def __init__(self):
        self.MOVES = (None,)*6
        self.RED = None
        self.BLUE = None
        self.YELLOW = None
        self.GREEN = None
        self.health = None
        self.MINOR_POWER = None
        self.MAJOR_POWER = None
        self.player = None
        self.position = (None,) * 3

    def activate_move(self):
        roll = random.randint(0, 5)
        move_range = range(0, self.MOVES[roll]+1)
        return TargetingInfo(self.position, move_range, linear=False,
                                  los=False, target_type=type(None), wrap=True)

    def move_to(self, pos):
        self.position = pos

    def activate_search(self):
        return TargetingInfo(self.position, [0, 1], linear=False, los=True,
                             target_type=Artifact)

    def search(self):
        return random.randint(0, 5) >= self.BLUE

    def activate_attack(self):
        return TargetingInfo(self.position, [1], linear=False, los=True,
                             target_type=AbstractHero)

    def attack(self, other):
        roll = random.randint(0, 5)
        if roll >= self.RED:
            other.take_damage()  # TODO: do this here or outside?
            return True
        else:
            return False

    def activate_minor_power(self):
        pass

    def minor_power(self):
        pass

    def activate_major_power(self):
        pass

    def major_power(self):
        pass

    def take_damage(self):
        self.health -= 1
        if self.health <= 0:
            self.die()

    def die(self):
        pass
