from AbstractHero import AbstractHero
from TargetingInfo import TargetingInfo

class Aztec(AbstractHero):
    def __init__(self, master, ui, player, position):
        super().__init__(master, ui, player, position)
        self.NAME = 'AZTEC'
        self.BASE_HEALTH = 4
        self.MOVES = (1, 2, 3, 4, 5, 6)
        self.RED = 2
        self.BLUE = 2
        self.YELLOW = 5
        self.GREEN = None
        self.MINOR_POWER = 'ATLATL'
        self.MAJOR_POWER = 'SCOUTING'
        self.health = self.BASE_HEALTH
        self.is_alive = True

    def minor_power(self, die):
        target_info = TargetingInfo(self.position, [3, 4, 5],
                                    linear=True,
                                    los=True,
                                    target_type=AbstractHero)
        resolved = False
        for i in range(2):
            this_res = self.attack(die, target_info, self.YELLOW)
            resolved = resolved or this_res
        return resolved


