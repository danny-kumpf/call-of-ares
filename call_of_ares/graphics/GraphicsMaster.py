import call_of_ares.graphics.conversions as conv
from call_of_ares.abstract.Hero import Hero
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class GraphicsMaster:
    """
    This class handles the graphical interface with pygame
    """

    def __init__(self, master):
        self.master = master

        # Some constants
        self.SCREEN_SIZE_PX = (829, 863)  # in real units
        self.BKGD_CLR = (255, 255, 255)  # white
        self.WALL_CLR = (20, 20, 20)  # slate gray
        self.PPH = 71.5  # pixels per hex from flat to flat
        self.BOARD_SPRITE_WIDTH = 65  # in pixels
        self.PLAYER_COLORS = (
            (255, 0, 0),
            (11, 102, 35),
            (0, 0, 255),
            (0, 0, 0)
        )

        self.BORDER_WIDTH = 5/2
        self.FOUR_CORNERS = (
            (self.BORDER_WIDTH, self.BORDER_WIDTH),
            (self.SCREEN_SIZE_PX[0] - self.BORDER_WIDTH, self.BORDER_WIDTH),
            (self.SCREEN_SIZE_PX[0] - self.BORDER_WIDTH,
             self.SCREEN_SIZE_PX[1] - self.BORDER_WIDTH),
            (self.BORDER_WIDTH, self.SCREEN_SIZE_PX[1] - self.BORDER_WIDTH),
        )

        self.screen_size_m = tuple([dim / self.PPH
                                    for dim in self.SCREEN_SIZE_PX])
        self.target_font = pygame.font.Font(None, 36)
        self.screen = pygame.display.set_mode(self.SCREEN_SIZE_PX)

        self.WALL_SEGMENT_DISP_COORDS = []
        self.get_wall_segment_disp_coords()

        self.board_img = pygame.Surface(self.SCREEN_SIZE_PX)
        self.populate_board_img()

        self.save_idx = 0

        self.last_timer_str = '00:00'
        self.text_bg = pygame.Surface((80, 80))
        self.text_bg.fill(self.BKGD_CLR)

        self.pixel_map = self.create_pixel_map()

        # Sounds
        self.hitmarker_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'hitmarker_sound.wav'))
        self.death_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'death_sound.mp3'))
        self.move_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'footsteps.mp3'))
        self.victory_token_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'victory_token_sound.mp3'))
        self.cancel_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'forced_redo.wav'))
        self.game_over_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'victory_fanfare.wav'))
        self.fail_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'fail.wav'))

    def save_board_image(self):
        save_name = os.path.join('graphics',
                                 'board_images',
                                 'board_image_%i.png' % self.save_idx)
        pygame.image.save(self.screen, save_name)
        self.save_idx += 1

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
        #self.save_board_image()
        self.draw_active_player_outline()
        pygame.display.update()

    def draw_board(self):
        self.screen.blit(self.board_img, (0, 0))

    def display_targets(self, targets):
        for idx, target in enumerate(targets):
            text_color = (0, 0, 0)
            text_bg = (255, 255, 255)  # white
            text_surface = self.target_font.render("%i" % idx, True, text_color,
                                                   text_bg)
            text_dims = text_surface.get_rect()[2:4]

            # Determine which occupant index the target is, so that we can place
            # the text over the portion of the tile covered by the target (if
            # there is more than one occupant)
            tile = target[0]
            tile_occupants = [occ for occ in self.master.board.entities[tile]
                              if not isinstance(occ, str)]
            try:
                occ_idx = tile_occupants.index(target[1])

                # Dist from left edge of tile to default position of center of text
                dead_center = self.BOARD_SPRITE_WIDTH / 2

                # Dist from left edge of tile to where we WANT the text center to be
                x_offset = ((occ_idx + 1) * self.BOARD_SPRITE_WIDTH
                            / (len(tile_occupants) + 1))

                # How far we have to move the default disp_pos[0] to make that true
                offset = dead_center - x_offset
                
            except ValueError:
                # Happens if target[1] is not in the entity list, which happens
                # if it's None (like for moving)
                offset = 0

            disp_pos = conv.cube_to_disp(
                tile,
                self.screen_size_m,
                self.PPH,
                obj_dim=text_dims)
            self.screen.blit(text_surface, (disp_pos[0] - offset, disp_pos[1]))
        #self.save_board_image()
        pygame.display.update()

    def draw_obj_list(self, occupants):
        """
        If there's a single entity, draw it. If more, crop the image and draw
        all of them.
        :param occupants:
        :return:
        """
        real_occupants = [item for item in occupants
                          if not isinstance(item, str)]
        n = len(real_occupants)
        if n > 0:
            width = self.BOARD_SPRITE_WIDTH/n
            for idx in range(n):
                area = (idx * width, 0, width, self.BOARD_SPRITE_WIDTH)
                real_occupants[idx].graphic.draw(area)

                if n == 2 and isinstance(real_occupants[idx], Hero):
                    # Display an additional image: the OTHER half of the hero's
                    # sprite, but with reduced alpha
                    inverse_area = ((1 - idx) * width, 0,
                                    width, self.BOARD_SPRITE_WIDTH)
                    real_occupants[idx].graphic.draw(inverse_area, alpha=0.5)

    def draw_all_walls(self):
        for wall_segment in self.WALL_SEGMENT_DISP_COORDS:
            pygame.draw.line(
                self.board_img,
                self.WALL_CLR,
                wall_segment[0],
                wall_segment[1],
                9  # width
            )

    def get_wall_segment_disp_coords(self):
        for wall_segment in self.master.board.WALL_SEGMENTS:
            disp_segment = []
            for endpoint in wall_segment:
                disp_segment.append(conv.real_coords_to_disp_coords(
                    endpoint,
                    self.screen_size_m,
                    self.PPH,
                ))
            self.WALL_SEGMENT_DISP_COORDS.append(disp_segment)

    def draw_board_tiles(self):
        for tile in self.master.board.ARTIFACT_COORDS[self.master.N_PLAYERS]:
            self.draw_hexagon(tile, (200, 200, 200), 0)

        for tile in self.master.board.MAJOR_ALTAR_COORDS[self.master.N_PLAYERS]:
            self.draw_hexagon(tile, (255, 255, 191), 0)

        for tile in self.master.board.MINOR_ALTAR_COORDS[self.master.N_PLAYERS]:
            self.draw_hexagon(tile, (255, 255, 191), 0)

        for tile in self.master.board.STATUE_COORDS[self.master.N_PLAYERS]:
            self.draw_hexagon(tile, (60, 60, 60), 0)

        for idx, tile_pair in enumerate(self.master.board.START_ZONES[self.master.N_PLAYERS]):
            for tile in tile_pair:
                self.draw_hexagon(tile, self.PLAYER_COLORS[idx], 0)

        for tile in self.master.board.tiles:
            self.draw_hexagon(tile, (150, 150, 150), 2)

    def populate_board_img(self):
        self.board_img.fill(self.BKGD_CLR)
        self.draw_board_tiles()
        self.draw_all_walls()

    def draw_hexagon(self, cube_coord, clr, width):
        cartesian_center = conv.cube_coords_to_cartesian(cube_coord)
        verts = conv.all_vertices(cartesian_center, flat_to_flat=1)
        pix_verts = [
            conv.real_coords_to_disp_coords(vert,
                                            self.screen_size_m,
                                            self.PPH)
            for vert in verts
        ]
        pygame.draw.polygon(self.board_img, clr, pix_verts, width=width)

    def draw_active_player_outline(self):
        pygame.draw.polygon(self.screen,
                            self.PLAYER_COLORS[self.master.player_idx],
                            self.FOUR_CORNERS,
                            width=int(2*self.BORDER_WIDTH))

    def update_turn_timer(self):
        """
        Update the turn timer display on the screen
        :return:
        """
        timer_str = self.turn_timer_to_str()
        if timer_str is not None and timer_str != self.last_timer_str:
            self.last_timer_str = timer_str
            text_surface = self.target_font.render(
                timer_str, True, (0, 0, 0), self.BKGD_CLR)

            self.screen.blit(self.text_bg, (10, 10))
            self.screen.blit(text_surface, (10, 10))
            pygame.display.update()

    def turn_timer_to_str(self):
        """
        Return a string representation of time remaining for the turn
        :return:
        """
        remaining = self.master.turn_time_remaining()
        if remaining is None:
            return None
        else:
            remaining = int(remaining) + 1
            remaining = max(remaining, 0)
            minutes = remaining//60
            seconds = remaining - 60*minutes
            return '%02d:%02d' % (minutes, seconds)

    def create_pixel_map(self):
        pixel_map = {}
        for idx in range(self.SCREEN_SIZE_PX[0]):
            for jdx in range(self.SCREEN_SIZE_PX[1]):
                pixel_map[(idx, jdx)] = []
        return pixel_map
    def play_hitmarker(self):
        pygame.mixer.Sound.play(self.hitmarker_sound)

    def play_death(self):
        pygame.mixer.Sound.play(self.death_sound)

    def play_move(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.move_sound)

    def play_victory_token(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.victory_token_sound)

    def play_cancel(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.cancel_sound)

    def play_game_over(self):
        pygame.mixer.Sound.play(self.game_over_sound)

    def play_fail(self):
        pygame.mixer.Sound.play(self.fail_sound)
