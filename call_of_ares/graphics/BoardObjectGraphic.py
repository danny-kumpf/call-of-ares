from call_of_ares.graphics.Graphical import Graphical
import call_of_ares.graphics.conversions as conv
import copy
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoardObjectGraphic(Graphical):
    def __init__(self, game_obj, img_path):
        super().__init__(game_obj.master.grm, size=(65, 65))
        self.game_obj = game_obj

        self.image = pygame.image.load(img_path)
        #self.blit(loaded, (0, 0))
        if self.image.get_alpha():
            self.image = self.image.convert_alpha()
            # self.base_image = self.image.convert_alpha()
        else:
            self.image = self.image.convert()
            self.image.set_colorkey((255, 0, 255))
            # self.base_image = self.image.convert()
            # self.base_image.set_colorkey((255, 0, 255))

        self.size = self.image.get_rect()[2:]  # should match above
        self.disp_coords = []
        self.last_update_disp_coords = []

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
        # TODO: move this method to BoardGraphic? Call it draw_entity or something?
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
        upper_left = copy.copy(self.disp_coords)
        if area is not None:
            upper_left[0] += area[0]
            upper_left[1] += area[1]
        self.grm.board.image.blit(image, tuple(upper_left), area)

        if self.disp_coords != self.last_update_disp_coords:
            # This activates the first time the obj goes down, and then any time
            # it moves.
            self.update_pixel_map()

        self.last_update_disp_coords = self.disp_coords

    def update_disp_coords(self):
        self.disp_coords = list(conv.cube_to_disp(
            self.game_obj.position,
            self.grm.board.board_size_m,
            self.grm.board.PPH,
            obj_dim=self.size))

    def update_pixel_map(self):
        """
        Add all of this object's non-transparent pixels to the pixel map,
        pointing back to this object
        :return:
        """
        # Remove our old position from the map
        if len(self.last_update_disp_coords) > 0:
            for idx in range(self.size[0]):
                for jdx in range(self.size[1]):
                    #if self.image.get_at((idx, jdx))[3] == 255:
                    abs_pos = (idx + int(self.last_update_disp_coords[0]),
                               jdx + int(self.last_update_disp_coords[1]))
                    if self in self.grm.board.pixel_map[abs_pos]:
                        self.grm.board.pixel_map[abs_pos].remove(self.game_obj)

        # Add our new position
        for idx in range(self.size[0]):
            for jdx in range(self.size[1]):
                #if self.image.get_at((idx, jdx))[3] == 255:
                abs_pos = (idx + int(self.disp_coords[0]),
                           jdx + int(self.disp_coords[1]))
                if self not in self.grm.board.pixel_map[abs_pos]:
                    self.grm.board.pixel_map[abs_pos].append(self.game_obj)

    def highlight(self, color=None):
        if self.game_obj.position is None:
            super().highlight(color)
        else:
            board = self.grm.children['board'][0]
            board.highlight_at(self.game_obj.position)
            self.grm.redraw_board()

    def un_highlight(self):
        if self.game_obj.position is None:
            super().un_highlight()
        else:
            self.grm.board.update()
            self.grm.redraw_board()
