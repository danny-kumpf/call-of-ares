from call_of_ares.graphics.OutlinedBox import OutlinedBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxWithImage(OutlinedBox):
    """
    Outlined box that contains a single line of centered text
    """
    def __init__(self, grm, size, img_path, border_w=4, border_clr=(0, 0, 0),
                 game_obj=None, color=(255, 255, 255)):
        super().__init__(
            grm,
            size,
            color=color,  # will be totally covered, unless transparency
            border_w=border_w,
            border_clr=border_clr
        )
        self.img_path = img_path
        self.game_obj = game_obj

        img = self.load_crop_transform(img_path).convert_alpha()
        self.blit(img, (self.BORDER_WIDTH, self.BORDER_WIDTH))

    def load_crop_transform(self, img_path):
        """
        1. Load the image at img_path
        2. Crop it to the correct aspect ratio. Cut off the bottom if it's too
           tall, or cut evenly from both sides if it's too wide
        3. Scale the image to fit within self.size

        :param img_path:
        :return:
        """
        full_img = pygame.image.load(img_path).convert_alpha()
        full_rect = full_img.get_rect()
        aspect = full_rect[2]/full_rect[3]
        real_size = (self.size[0] - 2*self.BORDER_WIDTH,
                     self.size[1] - 2*self.BORDER_WIDTH)
        desired_aspect = real_size[0]/real_size[1]

        if aspect >= desired_aspect:
            cropped_size = (full_rect[3]*desired_aspect, full_rect[3])
            area_rect = ((full_rect[2] - cropped_size[0])/2,
                         0,
                         cropped_size[0],
                         cropped_size[1])
            cropped_img = pygame.Surface(cropped_size).convert()
        else:
            cropped_size = (full_rect[2], full_rect[2]/desired_aspect)
            area_rect = (0,
                         0,
                         cropped_size[0],
                         cropped_size[1])
            cropped_img = pygame.Surface(cropped_size).convert()
        cropped_img.blit(full_img, (0, 0), pygame.Rect(area_rect))
        final_img = pygame.transform.scale(
            cropped_img,
            real_size
        )
        return final_img

    def get_clicked(self, pos, **kwargs):
        return [self.game_obj]