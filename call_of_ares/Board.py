from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.misc.Crown import Crown
import call_of_ares.graphics.conversions as conv
import call_of_ares.misc.intersections as isc
from call_of_ares.abstract.Hero import Hero
import call_of_ares.misc.dijkstra as djikstra


class Board:
    """
    A Board is implemented as a list of Hexagonal Cube Coordinates
    https://www.redblobgames.com/grids/hexagons/#distances
    """

    def __init__(self, master):
        self.master = master
        if self.master.N_PLAYERS == 4:
            self.tiles = self.construct_board(6)
        elif self.master.N_PLAYERS == 3:
            self.tiles = self.construct_board(5)  # 3p board is smaller

        self.START_ZONES = {
            4: (
                ((6, -5), (6, -4)),
                ((2, 4), (1, 5)),
                ((-6, 5), (-6, 4)),
                ((-2, -4), (-1, -5))
            ),
            3: (
                ((1, -5), (2, -5)),
                ((3, 2), (4, 1)),
                ((-5, 4), (-5, 3)),
            )
        }

        self.walls = []
        self.ARTIFACT_COORDS = {
            4: [
                (-5, 5),  (-5, 6),  (-4, 6),  (-2, 6),  (-1, 6),   (0, 5),   (3, 3),
                (4, 2),    (5, 1),   (4, 0),  (6, -1),  (6, -2),  (6, -3),  (5, -5),
                (5, -6),  (4, -6),  (2, -6),  (1, -6),  (0, -5), (-3, -3), (-4, -2),
                (-5, -1), (-4, 0),  (-6, 1),  (-6, 2),  (-6, 3),  (-3, 3),   (0, 3),
                (-1, 2),  (-2, 2),  (1, 1),   (-1, 0), (-1, -1),
                (1, -1),  (1, -2),  (2, -2),  (3, -3),  (0, -3), (0, 0),
                (-2, 0), (0, 1), (2, 0), (-3, -1), (-3, 1), (3, 1), (3, -1)
            ],
            3: [
                (0, 2), (1, 1), (2, 0), (2, -1), (1, -2), (0, -2), (-1, -1),
                (-2, 1), (-2, 0), (-2, -2), (-1, 2), (-2, 2), (2, -2), (-4, 4),
                (-3, 5), (-2, 5),  (0, 4), (1, 4), (5, -2), (2, 3), (4, 0),
                (5, -3), (4, -4), (-3, -2), (4, -5), (3, -5), (0, -4), (-2, -3),
                (-5, 2), (4, -2), (-2, 4), (-4, 0), (-5, 1),
            ],

        }

        self.STATUE_COORDS = {
            4: [
                (5, 0), (2, -1), (0, -2), (-2, 1), (3, -6), (-5, 0), (0, 2),
                (-3, 6)
            ],
            3: [
                (0, 0), (-3, 1), (1, 2), (2, -3), (-1, 5), (5, -4),
                (-4, -1)
            ]
        }

        self.MINOR_ALTAR_COORDS = {
            4: [
                (-5, 2), (-3, -2), (5, -2), (3, 2), (-1, 1), (1, 0), (0, -1)
            ],
            3: [
                (0, -1), (-1, 1), (1, 0), (-1, -4), (-4, 5), (5,-1)
            ],
        }

        self.MAJOR_ALTAR_COORDS = {
            4: [
                (-2, 4), (-3, 0), (2, -4), (3, 0)
            ],
            3: [
                (-2, -1), (3, -2), (-1, 3)
            ],
        }
        self.entities = {tile: list() for tile in self.tiles}
        self.add_static_entities()

        self.UNIT_VECTORS = (
            (0, 1,),
            (1, 0,),
            (1, -1),
            (0, -1),
            (-1, 0),
            (-1, 1),
        )

        self.WALL_PAIRS = {
            4: {  # set of tuple
                ((-5, 5), (-5, 4)),
                #((-5, 5), (-4, 4)),
                ((-5, 5), (-6, 5)),
                ((-2, 4), (-2, 5)),
                ((-2, 4), (-3, 5)),
                ((-3, 6), (-3, 5)),
                ((-3, 6), (-2, 5)),
                ((0, 5), (1, 5)),
                ((0, 5), (1, 4)),
                #((0, 5), (0, 4)),
                ((3, 3), (2, 4)),
                ((3, 3), (2, 3)),
                ((3, 2), (2, 3)),
                ((3, 2), (2, 2)),
                ((5, 0), (4, 1)),
                ((5, 0), (4, 0)),
                ((5, 0), (5, -1)),
                ((5, -2), (4, -2)),
                ((5, -2), (5, -3)),
                ((6, -3), (5, -3)),
                ((6, -3), (6, -4)),
                ((5, -5), (6, -5)),
                ((5, -5), (5, -4)),
                #((5, -5), (4, -4)),
                ((2, -4), (2, -5)),
                ((2, -4), (3, -5)),
                ((3, -6), (2, -5)),
                ((3, -6), (3, -5)),
                ((0, -5), (-1, -5)),
                ((0, -5), (-1, -4)),
                #((0, -5), (0, -4)),
                ((-3, -3), (-2, -4)),
                ((-3, -3), (-2, -3)),
                ((-3, -2), (-2, -3)),
                ((-3, -2), (-2, -2)),
                ((-5, 0), (-4, -1)),
                ((-5, 0), (-4, 0)),
                ((-5, 0), (-5, 1)),
                ((-6, 3), (-6, 4)),
                ((-6, 3), (-5, 3)),
                ((-5, 2), (-5, 3)),
                ((-5, 2), (-4, 2)),
                ((-3, 2), (-2, 1)),
                ((-3, 1), (-2, 1)),
                ((0, 2), (-1, 3)),
                ((0, 2), (0, 3)),
                ((0, 2), (1, 2)),
                ((0, 2), (1, 1)),
                ((3, -1), (2, -1)),
                ((3, -2), (2, -1)),
                ((0, -2), (-1, -1)),
                ((0, -2), (-1, -2)),
                ((0, -2), (0, -3)),
                ((0, -2), (1, -3)),
                ((-2, 1), (-2, 0)),   # added
                ((2, 0), (2, -1)),  # added
                ((2, -2), (2, -1)),  # added
                ((-2, 2), (-2, 1)),   # added
            },
            3: {
                ((-2, 2), (-2, 3)),
                ((-1, 2), (-2, 3)),
                ((0, 2), (0, 3)),
                ((1, 2), (0, 3)),
                ((1, 2), (1, 3)),
                ((1, 2), (2, 2)),
                ((1, 2), (2, 1)),
                ((1, 1), (2, 1)),
                ((3, -1), (2, 0)),
                ((3, -1), (2, -1)),
                ((2, -2), (3, -3)),
                ((2, -3), (3, -3)),
                ((2, -3), (3, -4)),
                ((2, -3), (2, -4)),
                ((2, -3), (1, -3)),
                ((1, -2), (1, -3)),
                ((-1, -2), (-1, -1)),
                ((-1, -2), (0, -2)),
                ((-2, 0), (-3, 0)),
                ((-3, 1), (-3, 0)),
                ((-3, 1), (-4, 1)),
                ((-3, 1), (-4, 2)),
                ((-3, 1), (-3, 2)),
                ((-2, 1), (-3, 2)),
                ((0,-4),(1,-5)),
                ((3,-5), (2,-5)),
                ((4,1), (4,0)),
                ((3,2), (2,3)),
                ((-5,4), (-4,4)),
                ((-5,3), (-5,2)),
                ((-4,4), (-4,3)),
                ((3,1), (4,0)),
                ((0,-4), (1,-4)),
                ((-1,4), (-2,5)),
                ((-1,4), (-1,5)),
                ((-1,4), (0,4)),
                ((4,-3), (4,-4)),
                ((4,-3), (5,-4)),
                ((4,-3), (5,-3)),
                ((-3,-1), (-4,0)),
                ((-3,-1), (-4,-1)),
                ((-3,-1), (-3,-2)),
                ((0,0), (0,-1)),
                ((0,0), (-1,1)),
                ((0,0), (1,0)),
                ((-1,-4), (-1,-3)),
                ((-4,5), (-3,4)),
                ((5,-1), (4,-1)),
            }
        }

        self.WALL_SEGMENTS = []
        self.generate_cartesian_wall_segments()

        self.heroless_graph_distances = {}
        self.calculate_heroless_graph_distances()

        self.one_hero_graph_distances = {}  # see misc.dijkstra.py

    def has_los(self, cartesian_a, tile_b):
        """
        Determine whether coord a has line-of-sight to coord b
        :param a:
        :param b:
        :return:
        """
        cartesian_b = conv.cube_coords_to_cartesian(tile_b)
        intersect_amount = 0
        for wall_segment in self.WALL_SEGMENTS:
            # additional_intersect is:
            # 0 if the LOS line misses this wall, or if the wall is perfectly
            #   colinlear with the LOS line
            # 1 if the wall ENDPOINT is on the LOS line
            # 2 if the wall passes clear through the LOS line
            additional_intersect = isc.do_intersect(
                cartesian_a,
                cartesian_b,
                wall_segment[0],
                wall_segment[1])
            intersect_amount += additional_intersect
            if intersect_amount >= 2:
                return False
        return True

    def wrap_distance(self, start, end, use_hero=False):
        """
        Determine the path distance between points a and b, allowing the path
        to wrap around objects in the way.

        Assumes self.calculate_graph_distances(hero) has been called for the
        correct hero, if use_hero is true. Don't want to call it from in here,
        because we're going to call this function on every tile, and we only
        need to call that fn once.
        :param target_tile:
        :param use_hero:
        :return:
        """
        if use_hero:
            # Assumes you've called self.calculate_graph_distances(rules.hero)
            # Dont need start tile, it's baked in to the one_hero graph
            return self.one_hero_graph_distances[end]
        else:
            return self.heroless_graph_distances[start][end]

    def is_linear(self, tile1, tile2):
        cube_1 = (tile1[0], tile1[1], -(tile1[0] + tile1[1]))
        cube_2 = (tile2[0], tile2[1], -(tile2[0] + tile2[1]))
        return any([cube_1[idx] == cube_2[idx]
                    for idx in range(len(cube_2))])

    def is_valid_target(self, tile, rules, cartesian_position=None):
        """
        Determine if tile 'target' contains a valid target, given the rules.
        Return the target if so.
        """

        occupants = self.entities[tile]
        has_valid_target, target = rules.target_validity(occupants)
        if not has_valid_target:
            return False, target

        range_condition = self.cube_distance(rules.position, tile) in rules.range
        if not range_condition:
            return False, target

        linear_condition = (True if not rules.linear
                            else self.is_linear(rules.position, tile))
        if not linear_condition:
            return False, target

        use_hero = rules.hero is not None
        wrap_condition = (
            True if not rules.wrap
            else self.wrap_distance(rules.position, tile, use_hero)
                 in rules.range)
        if not wrap_condition:
            return False, target

        # This one is computationally expensive, so hope it's already been
        # short-circuited away
        los_condition = (True if not rules.los
                         else self.has_los(cartesian_position, tile))
        if not los_condition:
            return False, target

        return True, target

    def get_valid_targets(self, rules, tiles=None):
        """
        Return a list of all squares that are valid targets from the start square
        with these RangeOptions
        :param rules:
        :return: (list of tuple of tile, target).
            The return list is flattened so that if one tile has multiple
            targets, there are two entries in the list for that tile
        """
        if tiles is None:
            tiles = self.tiles

        if rules.los:
            cartesian_position = conv.cube_coords_to_cartesian(rules.position)
        else:
            cartesian_position = None

        if rules.wrap and rules.hero is not None:
            # Need to calculate shortest paths for this particular hero.
            # Cant pre-compute this, since heroes move around and block things.
            self.calculate_graph_distances(rules.hero)

        valid_targets = []
        for tile in tiles:
            is_valid, target = self.is_valid_target(tile, rules, cartesian_position)
            if not isinstance(target, list) and is_valid:
                valid_targets.append((tile, target))
            elif is_valid:
                valid_targets = (valid_targets
                                 + [(tile, item) for item in target])

        return valid_targets

    def get_targets_per_direction(self, rules):
        """
        For each of the six linear directions, get all targets that are allowed
        by the rules. It is assumed that rules.linear is true if we're checking
        directionality.

        :param rules:
        :return:
            A len-6 list of list of (tile, object). Each element of the parent
            list is a list of targets available in that particular direction.
            The six directions are defined by board.unit_vectors.
        """
        directional_targets = []
        directions = []
        for uv in self.UNIT_VECTORS:
            tiles_in_direction = []
            tile = tuple([rules.position[idx] + uv[idx]
                          for idx in range(len(uv))])

            # Get the list of tiles for this direction by adding the unit vector
            # for this direction to the start position until we hit the end of
            # the board
            added_direction = False
            while tile in self.entities:
                if not added_direction:
                    directions.append(tile)
                    added_direction = True

                tiles_in_direction.append(tile)

                # Get the next tile in this direction by adding the unit vector
                tile = tuple([tile[idx] + uv[idx] for idx in range(len(uv))])

            directional_targets.append(
                self.get_valid_targets(rules, tiles=tiles_in_direction))

        return directional_targets, directions

    def get_aoe_targets(self, target_rules, aoe_rules):
        """
        For each targetable tile for an AoE attack, return the list of targets
        that the attack would hit, if that tile is targeted.
        :param rules:
        :return:
        """
        targets_per_origin = []
        origin_tiles = []
        aoe_origins = self.get_valid_targets(target_rules)
        for aoe_origin in aoe_origins:
            aoe_rules.position = aoe_origin[0]
            targets = self.get_valid_targets(aoe_rules)
            targets_per_origin.append(targets)
            origin_tiles.append(aoe_origin[0])
        return targets_per_origin, origin_tiles

    def add(self, tile, entity):
        """
        Add an entity to a tile
        :return:
        """
        self.entities[tile].append(entity)

    def remove(self, tile, entity):
        """
        Remove an entity from a tile
        :param tile:
        :param entity:
        :return:
        """
        self.entities[tile].remove(entity)

    def add_static_entities(self):
        # Add the string '<color>_START_ZONE' to each start zone tile. This
        # prevents other players from moving into there
        for idx in range(len(self.START_ZONES[self.master.N_PLAYERS])):
            color = self.master.PLAYER_COLORS[idx]
            for tile in self.START_ZONES[self.master.N_PLAYERS][idx]:
                self.entities[tile].append('%s_START_ZONE' % color)

        # Add the string 'STATUE' to statue tiles. This prevents movement onto
        # statue tiles.
        for tile in self.STATUE_COORDS[self.master.N_PLAYERS]:
            self.entities[tile].append('STATUE')

    def add_all_artifacts(self):
        # Create artifacts and other entities
        for tile in self.ARTIFACT_COORDS[self.master.N_PLAYERS]:
            self.add(tile, self.master.create_artifact(tile))

    def add_all_crowns(self):
        for tile in self.STATUE_COORDS[self.master.N_PLAYERS]:
            crowns = self.master.create_crowns(tile)
            for crown in crowns:
                self.add(tile, crown)

    def add_all_altars(self):
        for tile in self.MINOR_ALTAR_COORDS[self.master.N_PLAYERS]:
            self.add(tile, self.master.create_minor_altar(tile))

        for tile in self.MAJOR_ALTAR_COORDS[self.master.N_PLAYERS]:
            self.add(tile, self.master.create_major_altar(tile))

    def generate_cartesian_wall_segments(self):
        for wall_pair in self.WALL_PAIRS[self.master.N_PLAYERS]:
            cartesian_segment = conv.wall_pair_to_wall_points(wall_pair)
            self.WALL_SEGMENTS.append(cartesian_segment)

    def calculate_neighbors(self, tile, hero=None):
        """
        Return a set of tiles that are traversable from this tile, for this
        hero
        :param tile:
        :return:
        """

        # Note: This is slightly different from Move.validity_fn, because we
        # are allowed to MOVE THROUGH allied heroes, but not STOP ON them.
        def has_obstruction(tile, hero):
            if hero is None:
                return False
            for item in self.entities[tile]:
                if isinstance(item, Hero) and item not in hero.player.heroes:
                    return True
                elif isinstance(item, str) and hero.player.color not in item:
                    # If the item is a str, it's <color>_START_ZONE or STATUE
                    return True
            return False

        neighbors = set()
        for uv in self.UNIT_VECTORS:
            possible_neighbor = tuple([tile[idx] + uv[idx]
                                       for idx in range(len(uv))])
            blocked = (possible_neighbor not in self.tiles
                       or has_obstruction(possible_neighbor, hero)
                       or (tile, possible_neighbor) in self.WALL_PAIRS[self.master.N_PLAYERS]
                       or (possible_neighbor, tile) in self.WALL_PAIRS[self.master.N_PLAYERS])
            if not blocked:
                neighbors.add(possible_neighbor)
        return neighbors

    def calculate_graph_distances(self, hero):
        """
        Create the "graph" data structure used by djikstra.py
        :return:
        """
        graph = {}
        for tile in self.tiles:
            graph[tile] = self.calculate_neighbors(tile, hero)
        self.one_hero_graph_distances = djikstra.calculate_distances(graph,
                                                                     hero.position)

    def calculate_heroless_graph_distances(self):

        heroless_graph = {}
        for tile in self.tiles:
            heroless_graph[tile] = self.calculate_neighbors(tile)

        for tile in heroless_graph:
            self.heroless_graph_distances[tile] = djikstra.calculate_distances(
                heroless_graph, tile)

    def money_for_standing_on(self, tile):
        """
        Some tiles give you money when you stand on them.
        :param tile:
        :return:
        """
        if self.cube_distance((0, 0), tile) <= self.master.CENTER_MONEY_RADIUS:
            money = 1
        else:
            money = 0
        return money

    @staticmethod
    def construct_board(size):
        coords = []
        for x in range(-size, size+1):
            if x <= 0:
                y = size
                z = -(x + y)
            else:
                z = -size
                y = -(x + z)
            while max(abs(x), abs(y), abs(z)) <= size:
                tile = (x, y, z)
                is_corner = 0 in tile and size in tile
                if not is_corner:
                    coords.append((x, y))
                y -= 1
                z += 1

        return coords

    @staticmethod
    def cube_distance(a, b):
        a2 = -(a[0] + a[1])
        b2 = -(b[0] + b[1])
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a2 - b2))

