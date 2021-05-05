from call_of_ares.graphics.LabeledBox import LabeledBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxContainer(LabeledBox):
    """
    Labeled box that contains a single row or column of objects. Objects can be
    added or removed, and the box will arrange them nicely
    """
    def __init__(self, grm, header, size, orientation, player_idx):
        super().__init__(
            grm,
            header,
            size,
            text_sz=30,
            box_clr=grm.LIGHT_PLAYER_COLORS[player_idx],
            header_clr=grm.DARK_PLAYER_COLORS[player_idx]
        )
        self.orientation = orientation  # 0 for x, 1 for y
        self.GAP = 10  # nominal gap between items
        self.contents = []
        self.contents_size = None
        self.create_pixel_map()

    def add(self, game_obj):
        """
        Add a game object (that has a .graphic member) to this container
        :param game_obj:
        :return:
        """
        self.contents.append(game_obj)
        if self.contents_size is None:
            self.contents_size = game_obj.graphic.size
        self.update()

    def remove(self, game_obj):
        """
        Remove a game object from this container. Does nothing if it's not in
        the container.
        :param game_obj:
        :return:
        """
        if game_obj in self.contents:
            self.contents.remove(game_obj)
            self.update()

    def update(self):
        """
        Draw all of this box's contents onto the box image, and then draw the
        header and box images onto self.image
        :return:
        """
        # Box background and border
        self.box_image.fill(self.BOX_BKG_CLR)
        pygame.draw.rect(
            self.box_image,
            self.BORDER_CLR,
            (0, 0, self.BOX_RECT[2], self.BOX_RECT[3]),
            self.BORDER_WIDTH
        )

        # Draw the Box contents
        if self.orientation == 0:
            top_lefts = self.get_top_lefts_x(self.BOX_RECT[2:],
                                             self.contents_size,
                                             len(self.contents),
                                             self.GAP)
        else:
            top_lefts = self.get_top_lefts_y(self.BOX_RECT[2:],
                                             self.contents_size,
                                             len(self.contents),
                                             self.GAP)
        self.create_pixel_map()  # clear it
        for idx in range(len(top_lefts)):
            modified_pix = self.box_image.blit(self.contents[idx].graphic.image,
                                               tuple(top_lefts[idx]))
            for i in range(modified_pix[2]):
                for j in range(modified_pix[3]):
                    abs_pos = (self.BOX_RECT[0] + modified_pix[0] + i,
                               self.BOX_RECT[1] + modified_pix[1] + j)

                    # Overwrite what was there already. Only one thing per pixel.
                    self.pixel_map[abs_pos] = [self.contents[idx]]

        self.redraw()

    def get_top_lefts_x(self, outer_dims, inner_dims, n, buffer=0):
        """
        For placing n items of rect inner_dims inside of outer_dims, along the
        x dimension, return the list of top left corners
        """
        # TODO: can decrease num of args by using class members
        # TODO: Can easily make this work even if all items are not the same size
        if n == 0:
            return []

        y = (outer_dims[1] - inner_dims[1]) / 2
        top_lefts = [[buffer, y]]
        if n > 1:
            gap = min(self.GAP, (outer_dims[0]-2*buffer-n*inner_dims[0])/(n-1))
            for i in range(n-1):
                last_x = top_lefts[-1][0]
                top_lefts.append([last_x+inner_dims[0]+gap, y])

        return top_lefts

    def get_top_lefts_y(self, outer_dims, inner_dims, n, buffer=0):
        """
        For placing n items of rect inner_dims inside of outer_dims, along the
        y dimension, return the list of top left corners
        """
        if n == 0:
            return []

        x = (outer_dims[0] - inner_dims[0]) / 2
        top_lefts = [[x, buffer]]
        if n > 1:
            gap = min(self.GAP, (outer_dims[1]-2*buffer-n*inner_dims[1])/(n-1))
            for i in range(n-1):
                last_y = top_lefts[-1][1]
                top_lefts.append([x, last_y+inner_dims[1]+gap])

        return top_lefts

    def get_clicked(self, pos):
        return self.pixel_map[pos]