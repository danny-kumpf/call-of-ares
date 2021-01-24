

class TargetingInfo:
    """
    Class to store info needed to find valid targets on the board
    """
    def __init__(self,
                 position,
                 range_list,
                 linear=False,
                 los=True,
                 target_type='HERO',
                 wrap=False):
        """
        Create a RangeOptions instance
        :param position (tuple of int):
        :param range_list (list of int):
            List of allowed ranges for this action. Eg, [0,1,2] for range of up
            to 2; [1] for a range of exactly 1.
        :param linear (bool):
            Whether this action is restricted to be linear.
        :param los (bool):
            Whether this action requires line of sight
        """
        self.position = position
        self.range = range_list
        self.linear = linear
        self.los = los
        self.target_type = target_type
        self.wrap = wrap
