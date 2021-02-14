import pygame
import numpy as np
import call_of_ares.graphics.conversions as conv


class GraphicsMaster:
    def __init__(self, master):
        self.master = master
        self.board_img = pygame.image.load(r'graphics\board.png')
        self.board_dims = self.board_img.get_rect()[2:4]

        # Some constants
        self.SCREEN_SIZE_PX = self.board_dims  # in real units
        self.BKGD_CLR = (255, 255, 255)  # white
        self.PPH = 71.5  # pixels per hex from flat to flat
        self.BOARD_SPRITE_WIDTH = 65  # in pixels

        self.screen_size_m = tuple([dim / self.PPH for dim in self.board_dims])
        self.target_font = pygame.font.Font(None, 36)
        self.screen = pygame.display.set_mode(self.SCREEN_SIZE_PX)

    def update_board(self):
        """
        Iterate through the board, and for each entity on the board, blit its
        BoardGraphic to the screen
        :return:
        """
        self.draw_board()

        entities = self.master.board.entities
        for tile in entities:
            self.draw_obj_list(entities[tile])
            # if len(entities[tile]) > 0:
            #     for game_obj in entities[tile]:
            #         if hasattr(game_obj, 'graphic') and game_obj.graphic is not None:  # placeholder
            #             game_obj.graphic.draw()
        pygame.display.update()

    def draw_board(self):
        self.screen.fill(self.BKGD_CLR)
        self.screen.blit(self.board_img, (0, 0))

    def display_targets(self, targets):
        for idx, target in enumerate(targets):
            text_color = (0, 0, 0)
            text_bg = (255, 215, 0)
            text_bg = (255, 255, 255)
            text_surface = self.target_font.render("%i" % idx, 1, text_color,
                                                   text_bg)
            text_dims = text_surface.get_rect()[2:4]
            disp_pos = conv.cube_to_disp(
                target[0],
                self.screen_size_m,
                self.PPH,
                obj_dim=text_dims)
            self.screen.blit(text_surface, disp_pos)
        pygame.display.update()

    def draw_obj_list(self, occupants):
        """
        If there's a single entity, draw it. If more, crop the image and draw
        all of them.
        :param occupants:
        :return:
        """
        n = len(occupants)
        if n > 0:
            width = self.BOARD_SPRITE_WIDTH/n
            for idx in range(n):
                area = (idx*width, 0, width, self.BOARD_SPRITE_WIDTH)
                if hasattr(occupants[idx], 'graphic') and occupants[idx].graphic is not None:
                    occupants[idx].graphic.draw(area)
