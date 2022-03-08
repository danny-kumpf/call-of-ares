import os
from call_of_ares.graphics.BoardObjectGraphic import BoardObjectGraphic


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
        self.text = self.NAME
        self.player = player
        self.master = player.master
        self.points = points
        self.REQUIRED_ROLL = 3
        self.graphic = None
        self.position = tile
        self.is_hidden = False
        self.link_graphic()

    def get_description(self):
        return (
            "CROWN (%s)\n"
            "POINTS: %i"
            % (self.player.NAME, self.points)
        )

    def link_graphic(self):
        sprite_path = os.path.join(
            'graphics',
            'board_objects',
            'crown_%s.png' % (self.player.color.lower()))
        self.graphic = BoardObjectGraphic(self, sprite_path)
