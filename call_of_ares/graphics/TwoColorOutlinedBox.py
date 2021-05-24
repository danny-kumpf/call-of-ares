from call_of_ares.graphics.OutlinedBox import OutlinedBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class TwoColorOutlinedBox(OutlinedBox):
    """
    Outlined box that contains a grid array of objects. Number of rows and
    columns are configurable, as is space between items. When added, items are
    re-scaled to fit in their spot, with unchanged aspect ratio.
    """
    def __init__(self, grm, size, left_color, right_color, border_w=4,
                 border_clr=(0, 0, 0), game_obj=None):
        self.RIGHT_BOX_BKGD_CLR = right_color
        super().__init__(
            grm,
            size,
            left_color,
            border_w=border_w,
            border_clr=border_clr,
            game_obj=game_obj
        )

    def get_empty_image(self):
        img = pygame.Surface(self.size).convert()
        img.fill(self.BOX_BKG_CLR)
        pygame.draw.rect(
            img,
            self.RIGHT_BOX_BKGD_CLR,
            (self.size[0]//2,
             self.BORDER_WIDTH,
             self.size[0] - self.size[0]//2 - self.BORDER_WIDTH,
             self.size[1] - 2 * self.BORDER_WIDTH),
        )
        pygame.draw.rect(
            img,
            self.BORDER_CLR,
            (0, 0, self.size[0], self.size[1]),
            self.BORDER_WIDTH*2-1
        )
        return img