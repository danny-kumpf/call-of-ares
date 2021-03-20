import os
from call_of_ares.graphics.BoardGraphic import BoardGraphic


class Crown:
    def __init__(self, player, points, tile):
        """
        Crown. Each player has their own set of crowns, and each is worth a
        certain number of points.

        :param player: (Player)
            Whose crown this is. They are the only player able to pick it up.
        :param points:
            How many points this crown is worth
        """
        self.NAME = 'CROWN (%i points)' % points
        self.player = player
        self.master = player.master
        self.points = points
        self.REQUIRED_ROLL = 3
        self.graphic = None
        self.position = tile
        self.link_graphic()

    def link_graphic(self):
        sprite_path = os.path.join(
            'dist',
            'graphics',
            'board_objects',
            'crown_%s.png' % (self.player.color.lower()))
        self.graphic = BoardGraphic(self, sprite_path)
