import pygame
import call_of_ares.graphics.conversions as conv


class BoardGraphic:
    def __init__(self, game_obj, img_path):
        self.master = game_obj.master
        self.graphics_master = self.master.graphics_master
        self.game_obj = game_obj

        self.image = pygame.image.load(img_path)
        self.image_dims = self.image.get_rect()[2:4]

    def draw(self, area=None):
        disp_coords = list(self.disp_coords())
        if area is not None:
            disp_coords[0] += area[0]
        self.graphics_master.screen.blit(self.image, tuple(disp_coords), area)

    def disp_coords(self):
        return conv.cube_to_disp(
            self.game_obj.position,
            self.graphics_master.screen_size_m,
            self.graphics_master.PPH,
            obj_dim=self.image_dims)
