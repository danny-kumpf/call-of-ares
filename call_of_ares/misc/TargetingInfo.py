

class TargetingInfo:
    """
    Class to store info needed to find valid targets on the board.
    """
    def __init__(self,
                 position,
                 range_list,
                 target_validity,
                 linear=False,
                 los=True,
                 wrap=False,
                 hero=None):
        """
        Create a RangeOptions instance
        :param position: (tuple of int)
            Hero's position
        :param range_list: (list of int)
            List of allowed ranges for this action. Eg, [0,1,2] for range of up
            to 2; [1] for a range of exactly 1.
        :param target_validity: (function handle)
            Function that takes in a list and returns a tuple of bool (whether
            any target in the list was valid) and the valid target object (or
            None if no targets were valid)
        :param linear: (bool)
            Whether this action is restricted to be linear.
        :param los: (bool)
            Whether this action requires line of sight
        """
        self.position = position
        self.range = range_list
        self.linear = linear
        self.los = los
        self.target_validity = target_validity
        self.wrap = wrap
        self.hero = hero
