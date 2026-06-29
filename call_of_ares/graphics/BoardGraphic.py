import call_of_ares.graphics.conversions as conv
from call_of_ares.misc.Coordinate import Coordinate
from call_of_ares.abstract.Hero import Hero
from call_of_ares.graphics.generic.Graphical import Graphical
from call_of_ares.graphics.gui.LabeledCheckbox import LabeledCheckbox
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import copy


class BoardGraphic(Graphical):
    """
    Graphic of the board and all its contents
    """

    def __init__(self, graphics_master, game_obj):
        super().__init__(size=(829, 863), game_obj=game_obj)
        self.grm = graphics_master
        self.master = graphics_master.master
        self.BKGD_CLR = gc.WHITE
        self.BORDER_CLR = gc.BLACK
        self.RANGE_CLR = gc.CYAN
        self.TARGET_CLR = gc.GREEN
        self.BORDER_WIDTH = 10
        self.BOARD_SPRITE_WIDTH = 65  # in pixels
        self.WALL_CLR = (20, 20, 20)  # slate gray
        self.PPH = 71.5  # pixels per hex from flat to flat
        self.target_font = pygame.font.Font(None, 36)
        self.board_size_m = tuple([dim / self.PPH
                                   for dim in self.size])
        self.n_highlights = self.initialize_n_highlights()

        self.text_bg = pygame.Surface((80, 80))
        self.text_bg.fill(self.BKGD_CLR)
        self.last_timer_str = '00:00'
        self.TICKER_THRESH = 10  # below this turn timer, play a tick every sec
        self.WARNING_THRESH = [20, 30]  # at these times, play a warning sound

        self.image = pygame.Surface(self.size).convert()

        # Construct the base image with no entities on the board. Never changes.
        self.money_layer = pygame.Surface(self.size).convert_alpha()
        self.money_layer.fill((0, 0, 0, 0))  # fully transparent
        self.BASE_IMAGE = pygame.Surface(self.size)
        self.BASE_IMAGE.fill(self.BKGD_CLR)
        self.draw_board_tiles()  # onto base image

        # Create a "Minor rewards only" checkbox
        checkbox_sz = (250, 25)
        self.checkbox = LabeledCheckbox(
            size=checkbox_sz,
            label="Always Take MINOR Rewards"
        )
        self.checkbox.register_on_click_fn(self.master.switch_only_minors)
        self.checkbox_rect = pygame.Rect(
            self.BORDER_WIDTH + 5,
            self.size[1] - self.BORDER_WIDTH - checkbox_sz[1] - 5,
            checkbox_sz[0],
            checkbox_sz[1])
        self.checkbox.add_hoverable_description(
            "If this box is green, you will not be prompted to choose a reward"
            " after a successful hit. You will automatically be given a MINOR"
            " REWARD."
        )
        self.add_child('checkbox', self.checkbox, self.checkbox_rect)
        self.BASE_IMAGE.blit(self.checkbox.image, self.checkbox_rect)

        # Construct the other layers
        self.entity_layer = pygame.Surface(self.size).convert_alpha()
        self.entity_layer.fill((0, 0, 0, 0))  # fully transparent

        self.range_layer = pygame.Surface(self.size).convert_alpha()
        self.range_layer.fill((0, 0, 0, 0))  # fully transparent

        self.target_layer = pygame.Surface(self.size).convert_alpha()
        self.target_layer.fill((0, 0, 0, 0))  # fully transparent

        self.target_num_layer = pygame.Surface(self.size).convert_alpha()
        self.target_num_layer.fill((0, 0, 0, 0))  # fully transparent

        self.wall_layer = pygame.Surface(self.size).convert_alpha()
        self.wall_layer.fill((0, 0, 0, 0))  # fully transparent
        self.draw_all_walls()

        # This one goes on top of everything
        self.overlay_layer = pygame.Surface(self.size).convert_alpha()
        self.overlay_layer.fill((0, 0, 0, 0))  # fully transparent

        self.layers = {
            'entities': self.entity_layer,
            'range': self.range_layer,
            'targets': self.target_layer,
            'target_nums': self.target_num_layer,
            'walls': self.wall_layer,
            'overlay': self.overlay_layer
        }
        self.highlighted_tiles = {}
        for key in self.layers:
            self.highlighted_tiles[key] = []

    def redraw_child(self, graphic):
        """
        The BoardGraphic was created before the Graphical heirarchy really
        became a thing, and so it's not exactly designed to work with the
        standard parent.redraw_child() framework. Our layers are configured
        differently from your typical Graphical object. The minors checkbox
        child is the only one we actually want to accept updates from and
        redraw when it calls parent.redraw_child(self)
        """
        if isinstance(graphic, LabeledCheckbox):
            self.BASE_IMAGE.blit(self.checkbox.image, self.checkbox_rect)
            self.redraw()
            for p in self.parents:
                p.redraw_child(self)

    def initialize_n_highlights(self):
        n_highlights = {}
        for tile in self.game_obj.tiles:
            n_highlights[tile] = 0
        return n_highlights

    def clear_entities(self, redraw=False):
        self.entity_layer.fill((0, 0, 0, 0))
        self.children.clear(self)
        self.add_child('checkbox', self.checkbox, self.checkbox_rect)  # TODO
        if redraw:
            self.redraw()

    def clear_range(self, redraw=False):
        self.range_layer.fill((0, 0, 0, 0))
        for tile_and_clr in self.highlighted_tiles['range']:
            self.n_highlights[tile_and_clr[0]] -= 1
        self.highlighted_tiles['range'] = []
        self.reset_targets()  # expand any target highlights that were shrunk

        if redraw:
            self.redraw()

    def clear_targets(self, redraw=False, and_numbers=False):
        self.target_layer.fill((0, 0, 0, 0))
        if and_numbers:
            self.target_num_layer.fill((0, 0, 0, 0))

        for tile_and_clr in self.highlighted_tiles['targets']:
            self.n_highlights[tile_and_clr[0]] -= 1
        self.highlighted_tiles['targets'] = []
        self.reset_range()  # expand any range highlights that were shrunk

        if redraw:
            self.redraw()

    def clear_overlay(self, redraw=False):
        self.overlay_layer.fill((0, 0, 0, 0))
        if redraw:
            self.redraw()

    def reset_targets(self):
        # Redraw any other highlights we have, and expand them if we can
        targ_hls = self.highlighted_tiles['targets']
        if len(targ_hls) > 0:
            self.clear_targets()
            for tile_and_clr in targ_hls:
                self.highlight_at('targets',
                                  tile_and_clr[0],
                                  tile_and_clr[1],
                                  redraw=False)

    def reset_range(self):
        # Redraw any other highlights we have, and expand them if we can
        rng_hls = self.highlighted_tiles['range']
        if len(rng_hls) > 0:
            self.clear_range()
            for tile_and_clr in rng_hls:
                self.highlight_at('range',
                                  tile_and_clr[0],
                                  tile_and_clr[1],
                                  redraw=False)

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
        self.image.blit(self.target_num_layer, (0, 0))
        self.image.blit(self.wall_layer, (0, 0))
        self.image.blit(self.overlay_layer, (0, 0))
        self.grm.redraw_board()

    def display_targets(self, targets):
        """
        :param targets:
            targets[0]: tuple; board coordinate tile
            targets[1]: game object on that tile
        """
        #self.clear_targets()
        for idx, target in enumerate(targets):
            text_color = gc.BLACK
            text_bg = gc.WHITE  # white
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
            self.target_num_layer.blit(text_surface,
                                       (disp_pos[0] - offset, disp_pos[1]))
            if tile not in [t[0] for t in self.highlighted_tiles['targets']]:
                self.highlight_at('targets', tile)
        self.redraw()

    def show_range(self, tiles, targeting=False, color=None):
        """
        Highlight a list of tiles in the range layer (or target layer, if
        targeting).
        """
        if not targeting:
            color = self.RANGE_CLR if color is None else color
            for t in tiles:
                self.highlight_at('range', t, color=color)
        else:
            color = self.TARGET_CLR if color is None else color
            for t in tiles:
                self.highlight_at('targets', t, color=color)
        self.redraw()

    def highlight_at(self, layer_name, tile, color=gc.GREEN, redraw=False):
        outer_bw = 7
        inner_bw = 3
        offset = (2 * self.n_highlights[tile]
                  * ((outer_bw - inner_bw)//2 + inner_bw))
        center = Coordinate.from_cube(tile)
        self.better_draw_hexagon(
            onto_surf=self.layers[layer_name],
            center=center,
            outer_h=max(0, self.PPH-offset),
            color=gc.BLACK,
            border_w=outer_bw)
        self.better_draw_hexagon(
            onto_surf=self.layers[layer_name],
            center=center,
            outer_h=max(0, self.PPH - offset - (outer_bw-inner_bw)),
            color=color,
            border_w=inner_bw)

        self.n_highlights[tile] += 1
        self.highlighted_tiles[layer_name].append((tile, color))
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
                area[0:1] is the upper left corner WITHIN entity.image of the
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

        # Only add to children if alpha is None; ie if the image is solid.
        # We want to hover the thing BELOW the hero if the hero is on top
        if alpha is None:
            covered_rect = pygame.Rect(upper_left[0],
                                       upper_left[1],
                                       area[2],
                                       area[3])
            self.add_child('entity_%i' % self.children.n,
                           entity,
                           covered_rect)

    def get_upper_left(self, entity):
        return [Coordinate.from_hex(entity.game_obj.position).pgpix[0] - entity.size[0]/2,
                Coordinate.from_hex(entity.game_obj.position).pgpix[1] - entity.size[1]/2]

    def update_turn_timer(self):
        """
        Update the turn timer display on the screen
        :return:
        """
        timer_str = self.master.timer.to_string()
        if timer_str is not None and timer_str != self.last_timer_str:
            self.last_timer_str = timer_str
            text_surface = self.target_font.render(
                timer_str, True, gc.BLACK, self.BKGD_CLR).convert()

            # We draw the text background instead of clearing the layer so that
            # we don't mess up the outline; but maybe this should be different
            self.overlay_layer.blit(self.text_bg, (10, 10))
            self.overlay_layer.blit(text_surface, (10, 10))
            self.redraw()

            self.handle_warning_sounds()

    def handle_warning_sounds(self):
        if not self.master.is_our_turn:
            return

        t_remaining = self.master.timer.get_remaining()
        if any(thresh - 0.5 < t_remaining < thresh + 0.5
               for thresh in self.WARNING_THRESH):
            self.master.grm.play_30s_warning()

        if t_remaining < self.TICKER_THRESH:
            self.master.grm.play_timer_tick()

    def draw_active_player_outline(self):
        # Note: don't really need to clear the layer first; all the outlines
        #       take up the same amount of space, so they clear each other.
        pygame.draw.rect(
            self.overlay_layer,
            gc.PLAYER_COLORS[self.master.player_idx],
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
        for tile in self.master.board.ARTIFACT_COORDS[self.master.settings.n_players]:
            self.draw_hexagon(tile, (200, 200, 200), 0)

        for tile in self.master.board.MAJOR_ALTAR_COORDS[self.master.settings.n_players]:
            self.draw_hexagon(tile, (255, 255, 191), 0)

        for tile in self.master.board.MINOR_ALTAR_COORDS[self.master.settings.n_players]:
            self.draw_hexagon(tile, (255, 255, 191), 0)

        for tile in self.master.board.STATUE_COORDS[self.master.settings.n_players]:
            self.draw_hexagon(tile, (60, 60, 60), 0)

        for idx, tile_pair in enumerate(self.master.board.START_ZONES[self.master.settings.n_players]):
            for tile in tile_pair:
                self.draw_hexagon(tile, gc.PLAYER_COLORS[idx], 0)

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
