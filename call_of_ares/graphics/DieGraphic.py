from call_of_ares.graphics.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class DieGraphic(Graphical):
    def __init__(self, game_obj):
        super().__init__(game_obj.master.grm)
        self.game_obj = game_obj

        self.BORDER_WIDTH = 5
        self.BORDER_COLOR = (0, 0, 0)  # black
        self.COLOR_DICT = {
            'WHITE': (255, 255, 255),
            'BLUE': (0, 25, 255),
            'RED': (255, 0, 25),
            'YELLOW': (255, 230, 0),
            'GREEN': (0, 107, 21),
            'PINK': (211, 0, 151)
        }
        self.size = (50, 50)
        self.image = pygame.Surface(self.size)
        self.image.fill(self.COLOR_DICT[self.game_obj.NAME])

        # Outline
        pygame.draw.rect(
            self.image,
            self.BORDER_COLOR,
            self.image.get_rect(),
            self.BORDER_WIDTH
        )

    def set_value(self):
        pass