from call_of_ares.graphics.generic.Graphical import Graphical
from call_of_ares.graphics.generic.BoxWithText import BoxWithText
from call_of_ares.graphics.generic.BoxWithImage import BoxWithImage
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class TokenGraphic(Graphical):
    """
    Collection of graphics representing a Token
    """
    def __init__(self, game_obj):
        size = (65, 65)
        super().__init__(size)
        self.grm = game_obj.master.grm
        self.master = game_obj.master

        self.game_obj = game_obj
        path = os.path.join('graphics',
                            'consumables',
                            '%s.png' % '_'.join(game_obj.NAME.lower().split()))

        icon_rect = pygame.Rect(0,
                                0,
                                self.size[0],
                                self.size[1])
        icon = BoxWithImage(icon_rect[2:],
                            img_path=path)
        self.add_child('icon', icon, icon_rect)

        counter_rect = pygame.Rect(self.size[0]//2,
                                   self.size[1]//2,
                                   self.size[0] - self.size[0]//2,
                                   self.size[1] - self.size[1]//2)
        counter = BoxWithText(counter_rect[2:],
                              color=(60, 60, 60),
                              text='%i' % game_obj.num_left,
                              text_sz=30,
                              text_clr=(255, 255, 255))
        self.add_child('counter', counter, counter_rect)

        self.redraw()

    def set_counter(self):
        self.children['counter'][0].set_text('%i' % self.game_obj.num_left)

    def get_clicked(self, pos, **kwargs):
        return [self.game_obj]
