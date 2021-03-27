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
        if self.image.get_alpha():
            self.image = self.image.convert_alpha()
        else:
            self.image = self.image.convert()
            self.image.set_colorkey((255, 0, 255))

        self.image_dims = self.image.get_rect()[2:4]
        self.disp_coords = []

    def draw(self, area=None, alpha=None, moved=True):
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

        self.update_disp_coords()
        upper_left = self.disp_coords
        if area is not None:
            upper_left[0] += area[0]
            upper_left[1] += area[1]
        self.graphics_master.screen.blit(image, tuple(upper_left), area)

        if moved:
            self.update_pixel_map()

    def update_disp_coords(self):
        self.disp_coords = list(conv.cube_to_disp(
            self.game_obj.position,
            self.graphics_master.screen_size_m,
            self.graphics_master.PPH,
            obj_dim=self.image_dims))

    def update_pixel_map(self):
        """
        Add all of this object's non-transparent pixels to the pixel map,
        pointing back to this object
        :return:
        """
        for idx in range(self.image_dims[0]):
            for jdx in range(self.image_dims[1]):
                #if self.image.get_at((idx, jdx))[3] < 255:
                abs_pos = (idx + int(self.disp_coords[0]),
                           jdx + int(self.disp_coords[1]))
                if self not in self.graphics_master.pixel_map[abs_pos]:
                    self.graphics_master.pixel_map[abs_pos].append(self)
