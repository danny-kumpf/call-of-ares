import call_of_ares.graphics.conversions as conv
from call_of_ares.graphics.conversions import Coordinate
from call_of_ares.abstract.Hero import Hero
from call_of_ares.graphics.Graphical import Graphical
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import copy


class BoardGraphic(Graphical):
    """
    Graphic of the board and all its contents
    """

    def __init__(self, graphics_master, game_obj):
        super().__init__(graphics_master, size=(829, 863), game_obj=game_obj)
        self.BKGD_CLR = (255, 255, 255)  # gray
        self.BORDER_CLR = (0, 0, 0)
        self.RANGE_CLR = (0, 255, 255)
        self.TARGET_CLR = (0, 255, 0)
        self.BORDER_WIDTH = 10
        self.BOARD_SPRITE_WIDTH = 65  # in pixels
        self.WALL_CLR = (20, 20, 20)  # slate gray
        self.PPH = 71.5  # pixels per hex from flat to flat
        self.target_font = pygame.font.Font(None, 36)
        self.board_size_m = tuple([dim / self.PPH
                                   for dim in self.size])

        self.text_bg = pygame.Surface((80, 80))
        self.text_bg.fill(self.BKGD_CLR)
        self.last_timer_str = '00:00'

        self.image = pygame.Surface(self.size).convert()

        # Construct the base image with no entities on the board. Never changes.
        self.money_layer = pygame.Surface(self.size).convert_alpha()
        self.money_layer.fill((0, 0, 0, 0))  # fully transparent
        self.BASE_IMAGE = pygame.Surface(self.size)
        self.BASE_IMAGE.fill(self.BKGD_CLR)
        self.draw_board_tiles()  # onto base image

        # Construct the other layers
        self.entity_layer = pygame.Surface(self.size).convert_alpha()
        self.entity_layer.fill((0, 0, 0, 0))  # fully transparent

        self.range_layer = pygame.Surface(self.size).convert_alpha()
        self.range_layer.fill((0, 0, 0, 0))  # fully transparent

        self.target_layer = pygame.Surface(self.size).convert_alpha()
        self.target_layer.fill((0, 0, 0, 0))  # fully transparent

        self.wall_layer = pygame.Surface(self.size).convert_alpha()
        self.wall_layer.fill((0, 0, 0, 0))  # fully transparent
        self.draw_all_walls()

        # This one goes on top of everything
        self.overlay_layer = pygame.Surface(self.size).convert_alpha()
        self.overlay_layer.fill((0, 0, 0, 0))  # fully transparent

        # Maps each pixel to the object list at that pixel
        self.create_pixel_map()

    def clear_entities(self, redraw=False):
        self.entity_layer.fill((0, 0, 0, 0))
        if redraw:
            self.redraw()

    def clear_range(self, redraw=False):
        self.range_layer.fill((0, 0, 0, 0))
        if redraw:
            self.redraw()

    def clear_targets(self, redraw=False):
        self.target_layer.fill((0, 0, 0, 0))
        if redraw:
            self.redraw()

    def clear_overlay(self, redraw=False):
        self.overlay_layer.fill((0, 0, 0, 0))
        if redraw:
            self.redraw()

    def redraw(self):
        """
        Draw all of our layers onto our image. The displayed image does not
        change until we call this function.
        :return:
        """
        self.image.blit(self.BASE_IMAGE, (0, 0))
        self.image.blit(self.entity_layer, (0, 0))
        self.image.blit(self.range_layer, (0, 0))
        self.image.blit(self.target_layer, (0, 0))
        self.image.blit(self.wall_layer, (0, 0))
        self.image.blit(self.overlay_layer, (0, 0))
        self.grm.redraw_board()

    def get_clicked(self, coord, **kwargs):
        return coord.hex
        #return self.master.board.entities[coord.hex]
        #return self.pixel_map[pos]

    def display_targets(self, targets):
        """
        :param targets:
            targets[0]: tuple; board coordinate tile
            targets[1]: game object on that tile
        """
        #self.clear_targets()
        for idx, target in enumerate(targets):
            text_color = (0, 0, 0)
            text_bg = (255, 255, 255)  # white
            text_surface = self.target_font.render("%i" % idx, True, text_color,
                                                   text_bg).convert()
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
                self.board_size_m,
                self.PPH,
                obj_dim=text_dims)
            self.target_layer.blit(text_surface, (disp_pos[0] - offset, disp_pos[1]))
            self.highlight_at(self.target_layer, tile)
        self.redraw()

    def show_range(self, tiles, targeting=False):
        """
        Highlight a list of tiles in the range layer (or target layer, if
        targeting).
        """
        if not targeting:
            self.clear_range()
            for t in tiles:
                self.highlight_at(self.range_layer, t, color=self.RANGE_CLR)
        else:
            for t in tiles:
                self.highlight_at(self.target_layer, t, color=self.TARGET_CLR)
        self.redraw()

    def highlight_at(self, layer, tile, color=(0, 255, 0), redraw=False):
        outer_bw = 7
        inner_bw = 3
        offset = 0
        center = Coordinate.from_cube(tile)
        self.better_draw_hexagon(
            onto_surf=layer,
            center=center,
            outer_h=self.PPH-offset,
            color=(0, 0, 0),
            border_w=outer_bw)
        self.better_draw_hexagon(
            onto_surf=layer,
            center=center,
            outer_h=self.PPH - offset - (outer_bw-inner_bw),
            color=color,
            border_w=inner_bw)
        if redraw:
            self.redraw()

    def redraw_entities(self):
        """
        Iterate through each tile and draw all entities onto the entity layer
        """
        self.clear_entities()
        for tile in self.game_obj.entities:
            self.draw_obj_list(self.game_obj.entities[tile])
        self.redraw()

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
                self.draw_entity(real_occupants[idx].graphic, area)

                if n == 2 and isinstance(real_occupants[idx], Hero):
                    # Display an additional image: the OTHER half of the hero's
                    # sprite, but with reduced alpha
                    inverse_area = ((1 - idx) * width, 0,
                                    width, self.BOARD_SPRITE_WIDTH)
                    self.draw_entity(real_occupants[idx].graphic,
                                     inverse_area,
                                     alpha=0.5)

    def draw_entity(self, entity, area=None, alpha=None):
        """
        :param entity: (BoardObjectGraphic)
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
            image = copy.copy(entity.image)
            image.convert_alpha()

            # Simulate image.set_alpha(alpha*255.0), from godlike answer to
            # https://stackoverflow.com/questions/4276850
            alpha_img = pygame.Surface(image.get_rect().size, pygame.SRCALPHA)
            alpha_img.fill((255, 255, 255, alpha*255.0))
            image.blit(alpha_img, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        else:
            image = entity.image

        upper_left = self.get_upper_left(entity)
        if area is not None:
            upper_left[0] += area[0]
            upper_left[1] += area[1]
        self.entity_layer.blit(image, tuple(upper_left), area)

    def get_upper_left(self, entity):
        return [Coordinate.from_hex(entity.game_obj.position).pgpix[0] - entity.size[0]/2,
                Coordinate.from_hex(entity.game_obj.position).pgpix[1] - entity.size[1]/2]

    def update_turn_timer(self):
        """
        Update the turn timer display on the screen
        :return:
        """
        timer_str = self.turn_timer_to_str()
        if timer_str is not None and timer_str != self.last_timer_str:
            self.last_timer_str = timer_str
            text_surface = self.target_font.render(
                timer_str, True, (0, 0, 0), self.BKGD_CLR).convert()

            # We draw the text background instead of clearing the layer so that
            # we don't mess up the outline; but maybe this should be different
            self.overlay_layer.blit(self.text_bg, (10, 10))
            self.overlay_layer.blit(text_surface, (10, 10))
            self.redraw()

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

    def draw_active_player_outline(self):
        # Note: don't really need to clear the layer first; all the outlines
        #       take up the same amount of space, so they clear each other.
        pygame.draw.rect(
            self.overlay_layer,
            self.grm.PLAYER_COLORS[self.master.player_idx],
            (0, 0, self.size[0], self.size[1]),
            self.BORDER_WIDTH
        )
        self.redraw()

    # Initial board construction below here
    def draw_all_walls(self):
        for wall_segment in self.master.board.WALL_SEGMENTS:
            pygame.draw.line(
                self.wall_layer,
                self.WALL_CLR,
                wall_segment[0].pgpix,
                wall_segment[1].pgpix,
                width=9  # width
            )
        # c1 = Coordinate.from_hex((0, 1))
        # c2 = Coordinate.from_hex((1, -4))
        # pygame.draw.line(
        #     self.wall_layer,
        #     (255, 0, 0),
        #     c1.pgpix,
        #     c2.pgpix,
        #     width=2  # width
        # )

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
                self.draw_hexagon(tile, self.grm.PLAYER_COLORS[idx], 0)

        for tile in self.master.board.tiles:
            self.draw_hexagon(tile, (150, 150, 150), 2)
            if self.master.board.cube_distance(tile, (0, 0)) <= self.master.CENTER_MONEY_RADIUS:
                self.draw_hexagon(tile, (0, 150, 0, 30), 0, onto=self.money_layer)

        self.BASE_IMAGE.blit(self.money_layer, (0, 0))

    def draw_hexagon(self, cube_coord, clr, width, onto=None):
        if onto is None:
            onto = self.BASE_IMAGE
        cartesian_center = conv.cube_coords_to_cartesian(cube_coord)
        verts = conv.all_vertices(cartesian_center, flat_to_flat=1)
        pix_verts = [
            conv.real_coords_to_disp_coords(vert,
                                            self.board_size_m,
                                            self.PPH)
            for vert in verts
        ]
        pygame.draw.polygon(onto, clr, pix_verts, width=width)

    def better_draw_hexagon(self, onto_surf, center, outer_h, color, border_w):
        """
        Draw a hexagon onto the surface "onto_surf", centered at the Coordinate
        "center", with outer flat-to-flat dimension outer_h.
        :param onto_surf:
        :param center:
        :param outer_h:
        :param clr:
        :param border_w:
        :return:
        """
        verts_pgpix = conv.all_vertices(center.pgpix, outer_h-2*(border_w//2))
        pygame.draw.polygon(onto_surf, color, verts_pgpix, width=border_w)
