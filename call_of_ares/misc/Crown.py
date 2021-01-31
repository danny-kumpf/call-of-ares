class Crown:
    def __init__(self, player, points):
        """
        Crown. Each player has their own set of crowns, and each is worth a
        certain number of points.

        :param player: (Player)
            Whose crown this is. They are the only player able to pick it up.
        :param points:
            How many points this crown is worth
        """
        self.player = player
        self.points = points
        self.REQUIRED_ROLL = 3
