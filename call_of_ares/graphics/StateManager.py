from call_of_ares.graphics.generic.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class StateManager(Graphical):
    """
    Displays ONLY ONE of its children at a time. Each of this class's children
    are responsible for filling the entire image; this class does not do any
    graphical displays of its own. The current "state" is just which child is
    currently being displayed.
    """
    def __init__(self, size):
        super().__init__(size=size)
        self.active = None  # the Graphical obj for our active state
        self.idx = 0
        self.state_name = ""
        self.last_state_name = ""

    def add_state(self, name, graphic, switch_to=False):
        """
        Add a new state with the given name and Graphical object
        """
        self.add_child(name, graphic,
                       pygame.Rect(0, 0, self.size[0], self.size[1]))
        if self.children.n == 1 or switch_to:
            self.switch_to_state(name)

    def switch_to_state(self, name):
        self.last_state_name = self.state_name
        self.idx = self.children.names.index(name)
        self.active = self.children.graphics[self.idx]
        self.state_name = self.children.names[self.idx]
        self.redraw()

    def increment_state(self):
        self.last_state_name = self.state_name
        self.idx += 1
        if self.idx >= self.children.n:
            self.idx = 0
        self.active = self.children.graphics[self.idx]
        self.state_name = self.children.names[self.idx]
        self.redraw()

    def redraw_child(self, graphic):
        """
        When one of our panels updates, we don't need to do anything here. This
        class is just a container. We just need to notify the parent.
        :param graphic:
        :return:
        """
        if graphic is self.active and self.accepting_updates:
            self.redraw()

    def redraw(self):
        """
        Different from Graphical's redraw, because here we only want to draw
        the active state
        :return:
        """
        self.draw_at(self.children.graphics.index(self.active))
        for p in self.parents:
            p.redraw_child(self)

    def which_rect_clicked(self, pos):
        if self.children.rects[self.idx].collidepoint(pos):
            return self.idx
        return -1

    def __getitem__(self, idx):
        return self.children.graphics[idx]