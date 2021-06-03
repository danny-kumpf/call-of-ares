from call_of_ares.graphics.Graphical import Graphical
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.BoxWithImage import BoxWithImage
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class TokenGraphic(Graphical):
    """
    Combination of a BoxWithText (representing the box header) and another
    BoxWithText (representing the contents of the main box)
    """
    def __init__(self, game_obj):
        size = (65, 65)
        super().__init__(game_obj.master.grm, size)

        self.game_obj = game_obj
        path = os.path.join('graphics',
                            'consumables',
                            '%s.png' % '_'.join(game_obj.NAME.lower().split()))

        icon_rect = pygame.Rect(0,
                                0,
                                self.size[0],
                                self.size[1])
        icon = BoxWithImage(self.grm,
                            icon_rect[2:],
                            img_path=path)
        self.add_child('icon', icon, icon_rect)

        counter_rect = pygame.Rect(self.size[0]//2,
                                   self.size[1]//2,
                                   self.size[0] - self.size[0]//2,
                                   self.size[1] - self.size[1]//2)
        counter = BoxWithText(self.grm,
                              counter_rect[2:],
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
