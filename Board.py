from TargetingInfo import TargetingInfo
from Artifact import Artifact

class Board:
    """
    A Board is implemented as a list of Hexagonal Cube Coordinates
    https://www.redblobgames.com/grids/hexagons/#distances
    """

    def __init__(self, size):
        self.coords = self.construct_board(size)
        self.walls = []
        self.entities = dict(zip(self.coords, [None for item in self.coords]))

        # Create artifacts
        self.entities[(-1, 1, 0)] = Artifact()

    def has_los(self, a, b):
        """
        Determine whether coord a has line-of-sight to coord b
        :param a:
        :param b:
        :return:
        """
        return True

    def wrap_distance(self, a, b):
        """
        Determine the path distance between points a and b, allowing the path
        to wrap around objects in the way
        :param a:
        :param b:
        :return:
        """
        return self.cube_distance(a, b)  # TODO

    def is_valid_target(self, target, rules):
        """
        Determine if point 'square' is a valid target, given the rules
        """
        range_condition = self.cube_distance(rules.position, target) in rules.range
        linear_condition = (True if not rules.linear
                            else any([rules.position[idx] == target[idx]
                                      for idx in range(3)]))
        los_condition = (True if not rules.los
                         else self.has_los(rules.position, target))
        wrap_condition = (True if not rules.wrap
                          else self.wrap_distance(rules.position, target) in rules.range)
        target_condition = isinstance(self.entities[target], rules.target_type)
        return (range_condition
                and linear_condition
                and los_condition
                and wrap_condition
                and target_condition)

    def get_valid_targets(self, rules):
        """
        Return a list of all squares that are valid targets from the start square
        with these RangeOptions
        :param rules:
        :return:
        """
        valid_targets = []
        for target in self.coords:
            if self.is_valid_target(target, rules):
                valid_targets.append(target)
        return valid_targets

    def get_entity_type(self, position):
        """
        Return what type of entity is at this position
        :param position:
        :return:
            'EMPTY', 'ENEMY_HERO', 'ALLY_HERO', 'ARTIFACT', 'STATUE', 'SHRINE'
        """
        return type(self.entities[position])

    def update(self, square, entity):
        """
        Update the self.entities dict whenever something moves
        :return:
        """
        self.entities[square] = entity

    @staticmethod
    def construct_board(size):
        coords = []
        for x in range(-size, size+1):
            if x <= 0:
                y = size
                z = -(x + y)
            else:
                z = -size
                y = -(x+z)
            while max(abs(x), abs(y), abs(z)) <= size:
                coords.append((x, y, z))
                y -= 1
                z += 1

        return coords

    @staticmethod
    def cube_distance(a, b):
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))



if __name__=='__main__':
    b = Board(6)

    options = TargetingInfo([3, 4, 5], linear=True, los=False)
    attacker = [0, 0, 0]

    hittable = b.get_valid_targets(attacker, options)

    for c in hittable:
        print(c)
