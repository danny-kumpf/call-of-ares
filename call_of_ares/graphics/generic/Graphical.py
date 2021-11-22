from call_of_ares.graphics.generic.GroupOfGraphics import GroupOfGraphics
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class Graphical:
    """
    Abstract base class for graphical objects. These objects have image and
    size members.
    """
    def __init__(self, size, game_obj=None):
        self.size = size  # subclasses override
        self.image = pygame.Surface(size).convert_alpha()  # subclasses override
        self.image.fill((0, 0, 0, 0))
        self.base_image = pygame.Surface(size).convert_alpha()
        self.base_image.fill((0, 0, 0, 0))
        self.highlight_layer = pygame.Surface(size).convert_alpha()
        self.highlight_layer.fill((0, 0, 0, 0))
        self.old_image = None
        self.parents = []
        self.children = GroupOfGraphics()
        self.pixel_map = {}
        self.is_highlighted = False
        self.game_obj = game_obj

        # If False, we wont redraw children when they tell us to
        self.accepting_updates = True

    def create_pixel_map(self):
        for idx in range(self.size[0]):
            for jdx in range(self.size[1]):
                self.pixel_map[(idx, jdx)] = []

    def highlight(self, color=None, discard=False):
        """
        Display a highlighted border for this object's image
        :return:
        """
        if color is None:
            color = gc.GREEN

        OW = 7
        IW = 3
        amt_in = int(OW/2)

        if discard:
            # Draw a corner-to-corner X. Black first, then colored
            pygame.draw.line(
                self.highlight_layer,
                gc.BLACK,
                (0, 0),
                (self.size[0], self.size[1]),
                OW
            )
            pygame.draw.line(
                self.highlight_layer,
                gc.BLACK,
                (self.size[0], 0),
                (0, self.size[1]),
                OW
            )
            pygame.draw.line(
                self.highlight_layer,
                color,
                (0, 0),
                (self.size[0], self.size[1]),
                IW
            )
            pygame.draw.line(
                self.highlight_layer,
                color,
                (self.size[0], 0),
                (0, self.size[1]),
                IW
            )

        # Draw the box outlines. Black first then colored.
        pygame.draw.rect(
            self.highlight_layer,
            gc.BLACK,
            (0, 0, self.size[0], self.size[1]),
            (OW-1)*2+1
        )
        pygame.draw.rect(
            self.highlight_layer,
            color,
            (amt_in, amt_in, self.size[0]-2*amt_in, self.size[1]-2*amt_in),
            IW
        )

        self.image.blit(self.highlight_layer, (0, 0))
        self.is_highlighted = True

        for p in self.parents:
            p.redraw_child(self)

    def gray_out(self):
        self.highlight_layer.fill(
            (gc.LIGHT_GRAY[0], gc.LIGHT_GRAY[1], gc.LIGHT_GRAY[2], 180)
        )
        self.image.blit(self.highlight_layer, (0, 0))
        self.is_highlighted = True

        for p in self.parents:
            p.redraw_child(self)

    def un_highlight(self):
        self.image = self.base_image.copy()
        self.highlight_layer.fill((0, 0, 0, 0))
        self.is_highlighted = False

        for p in self.parents:
            p.redraw_child(self)

    def add_child(self, name, graphic, rect):
        """
        Add a child graphic
        :param name: (str)
            Name of the graphic
        :param graphic:
            Graphical object
        :param rect:
            The rect within self at which to draw the child
        :return:
        """
        graphic.parents.append(self)
        self.children.add(name, graphic, rect)

    def remove_child(self, name, delete=False):
        """
        Remove a child graphic, and optionally delete it entirely
        :param name:
        :return:
        """
        removed = self.children.remove(name)
        if delete:
            del removed

    def redraw_child(self, graphic):
        """
        Draw this particular child graphic, if it is one of our children,
        and then notify our parent that we must be re-drawn
        :param graphic:
        :return:
        """
        if self.accepting_updates:
            idx = self.children.find(graphic)
            if idx >= 0:
                self.draw_at(idx)
            for p in self.parents:
                p.redraw_child(self)

    def draw_at(self, idx):
        """
        Draw our child sub-graphic at this index onto our image
        :param idx:
        :return:
        """
        self.blit(self.children.graphics[idx].image,
                  self.children.rects[idx][0:2])

    def redraw(self):
        """
        Redraw all of our children at their corresponding rects, and then
        notify the parent that we must be re-drawn
        :return:
        """
        for idx in range(self.children.n):
            self.draw_at(idx)
        for p in self.parents:
            p.redraw_child(self)

    def which_rect_clicked(self, pos):
        """
        Determine which of our children contains this position. Assumes that if
        there is an overlap, then you want the LATER child, ie the one on top.
        :param pos:
        :return:
        """
        for idx in range(self.children.n-1, -1, -1):
            if self.children.rects[idx].collidepoint(pos):
                return idx
        return -1

    def get_clicked(self, pos, **kwagrs):
        """
        Given the mouse position of a click (internal coordinates for the click
        within this object's image), return the list of game objects that the
        click was on.
        :param pos:
        :return:
        """
        if self.children.n == 0:
            return [] if self.game_obj is None else [self.game_obj]

        idx = self.which_rect_clicked(pos)
        if idx < 0:
            obj_list = []
        else:
            inner_pos = (pos[0] - self.children.rects[idx][0],
                         pos[1] - self.children.rects[idx][1])
            obj_list = self.children.graphics[idx].get_clicked(inner_pos,
                                                               **kwagrs)
        return obj_list

    def blit(self, surface, position):
        """
        Blit this surface onto our base image at position, and then blit our
        base image and highlight layer onto our main image
        :param surface:
        :param position:
        :return:
        """
        self.base_image.blit(surface, position)
        self.image.blit(self.base_image, (0, 0))
        #self.image = copy.copy(self.base_image).convert_alpha()
        if self.is_highlighted:
            self.image.blit(self.highlight_layer, (0, 0))

    @staticmethod
    def center_outer_inner(outer_size, inner_size):
        x = (outer_size[0] - inner_size[0])/2
        y = (outer_size[1] - inner_size[1])/2
        return x, y