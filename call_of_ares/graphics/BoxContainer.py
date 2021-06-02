from call_of_ares.graphics.OutlinedBox import OutlinedBox
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxContainer(OutlinedBox):
    """
    Outlined box that contains a single row or column of objects. Objects can be
    added or removed, and the box will arrange them nicely
    """
    def __init__(self, grm, size, orientation, color, border_w=4,
                 border_clr=(0, 0, 0), gap=10, invisible=False, game_obj=None):
        super().__init__(
            grm,
            size,
            color,
            border_w=border_w,
            border_clr=border_clr,
            invisible=invisible,
            game_obj=game_obj
        )
        self.orientation = orientation  # 0 for x, 1 for y
        self.GAP = gap  # nominal gap between items
        self.contents = []
        self.contents_size = None
        self.create_pixel_map()
        self.redraw()

    def add(self, graphic):
        """
        Add a game object (that has a .graphic member) to this container.
        Requires re-arranging the children graphics.
        :param graphic:
        :return:
        """
        if len(self.contents) == 0:
            self.contents_size = graphic.size
        self.contents.append(graphic)
        self.arrange_children()
        self.redraw()

    def remove(self, graphic):
        """
        Remove a game object from this container. Does nothing if it's not in
        the container.
        :param game_obj:
        :return:
        """
        if graphic in self.contents:
            self.contents.remove(graphic)
            self.arrange_children()
            self.redraw()

    def arrange_children(self):
        """
        From our contents, create the children graphics objects in the correct
        positions for sequential blitting
        :return:
        """
        self.children.clear(parent=self)

        # Get rect locations for contents
        if self.orientation == 0:
            top_lefts = self.get_top_lefts_x(self.size,
                                             self.contents_size,
                                             len(self.contents),
                                             buffer=self.GAP+self.BORDER_WIDTH,
                                             nom_gap=self.GAP)
        else:
            top_lefts = self.get_top_lefts_y(self.size,
                                             self.contents_size,
                                             len(self.contents),
                                             buffer=self.GAP+self.BORDER_WIDTH,
                                             nom_gap=self.GAP)
        for idx in range(len(top_lefts)):
            full_rect = pygame.Rect(top_lefts[idx][0],
                                    top_lefts[idx][1],
                                    self.contents_size[0],
                                    self.contents_size[1])
            self.add_child('item%i' % idx, self.contents[idx], full_rect)

    def redraw(self):
        """
        Clear the image first, then redraw all children
        :return:
        """
        if not self.invisible:
            self.blit(self.get_empty_image(), (0, 0))
        else:
            self.base_image = self.get_empty_image()
            self.image = self.get_empty_image()
            if self.is_highlighted:
                self.image.blit(self.highlight_layer, (0, 0))
        self.create_pixel_map()  # clear
        for idx in range(self.children.n):
            self.draw_at(idx)
        for p in self.parents:
            p.redraw_child(self)

    def redraw_child(self, graphic):
        # We always have to redraw everyone, since they overlap
        if self.accepting_updates:
            self.redraw()

    def draw_at(self, idx):
        """
        Draw the child graphic at this index. Assumes we don't have to refresh
        the background, because only this child is changing
        :param idx:
        :return:
        """
        rect = self.children.rects[idx]
        self.blit(self.children.graphics[idx].image, rect[0:2])
        for i in range(rect[0], rect[0] + rect[2] + 1):
            for j in range(rect[1], rect[1] + rect[3] + 1):
                self.pixel_map[(i, j)] = [self.children.graphics[idx].game_obj]

    def get_clicked(self, pos, **kwargs):
        return self.pixel_map[pos]

    @staticmethod
    def get_top_lefts_x(outer_size, inner_size, n, buffer=0, nom_gap=0):
        """
        For placing n items of rect inner_size inside of outer_dims, along the
        x dimension, return the list of top left corners
        """
        # TODO: Can easily make this work even if all items are not the same size
        if n == 0:
            return []

        y = (outer_size[1] - inner_size[1]) / 2
        top_lefts = [[buffer, y]]
        if n > 1:
            gap = min(nom_gap, (outer_size[0] - 2 * buffer - n * inner_size[0]) / (n - 1))
            for i in range(n-1):
                last_x = top_lefts[-1][0]
                top_lefts.append([last_x + inner_size[0] + gap, y])

        return top_lefts

    @staticmethod
    def get_top_lefts_y(outer_size, inner_size, n, buffer=0, nom_gap=0):
        """
        For placing n items of rect inner_size inside of outer_dims, along the
        y dimension, return the list of top left corners
        """
        if n == 0:
            return []

        x = (outer_size[0] - inner_size[0]) / 2
        top_lefts = [[x, buffer]]
        if n > 1:
            gap = min(nom_gap, (outer_size[1]-2*buffer-n*inner_size[1])/(n-1))
            for i in range(n-1):
                last_y = top_lefts[-1][1]
                top_lefts.append([x, last_y+inner_size[1]+gap])

        return top_lefts
