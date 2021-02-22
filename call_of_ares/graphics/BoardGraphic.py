import call_of_ares.graphics.conversions as conv
import copy
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoardGraphic:
    def __init__(self, game_obj, img_path):
        self.master = game_obj.master
        self.graphics_master = self.master.graphics_master
        self.game_obj = game_obj

        self.image = pygame.image.load(img_path)
        self.image_dims = self.image.get_rect()[2:4]

    def draw(self, area=None, alpha=None):
        """

        :param area:
            Passed as the third argument to screen.blit. If supplied:
                area[0:1] is the upper left corner WITHIN self.image of the
                          image subset that we're going to be blitting. Also,
                          we're going to offset the blitted x and y pos by
                          these two values
                area[2:4] is the dimensions of the area of self.image that we're
                          going to blit
        :param alpha:
            0 to 1, transparency of the image to be drawn
        :return:
        """
        if alpha is not None:
            image = copy.copy(self.image)
            image.convert_alpha()

            # Simulate image.set_alpha(alpha*255.0), from godlike answer to
            # https://stackoverflow.com/questions/4276850
            alpha_img = pygame.Surface(image.get_rect().size, pygame.SRCALPHA)
            alpha_img.fill((255, 255, 255, alpha*255.0))
            image.blit(alpha_img, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        else:
            image = self.image

        disp_coords = list(self.disp_coords())
        if area is not None:
            disp_coords[0] += area[0]
            disp_coords[1] += area[1]
        self.graphics_master.screen.blit(image, tuple(disp_coords), area)

    def disp_coords(self):
        return conv.cube_to_disp(
            self.game_obj.position,
            self.graphics_master.screen_size_m,
            self.graphics_master.PPH,
            obj_dim=self.image_dims)
