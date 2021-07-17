import numpy as np
import call_of_ares.misc.intersections as isc


def cube_coords_to_cartesian(cube):
    """
    Convert cube hex coordinate to a cartesian location in units of hexagon
    "height", where height is the length from one flat to another
    :param cube:
    :return:
    """
    x_hat = np.array([np.sqrt(3)/2, 0.5])
    y_hat = np.array([0, 1])
    return np.array(cube[0] * x_hat + cube[1] * y_hat)


def real_coords_to_disp_coords(coords, screen_size_m, ppm, camera_pos=(0,0), obj_dim=(0,0)):
    """
    In input "coords", the center of the screen is 0,0 with x increasing
    rightward and y increasing upward. In Pygame's display, the upper left
    corner is 0,0 with x increasing rightward and y increasing downward.

    :param coords: (Nx2 ndarray)
        Cartesian coords, but units "meters". ppm transfers from those
        units into pixel units
    :param camera_pos:(2x1)
    :param screen_size_m :(2x1)
    :param ppm: (1x1)
    :param obj_dim :
        Dimensions of the bounding box of this object, in pixels. Used to offset
        the disp coords b/c of the upper left stuff

    """
    x = (ppm * (coords[0] - camera_pos[0] + screen_size_m[0] / 2)
         - obj_dim[0] / 2)
    y = (ppm * (screen_size_m[1] / 2 - coords[1] + camera_pos[1])
         - obj_dim[1] / 2)
    return x, y


def cube_to_disp(cube, screen_size_m, ppm, camera_pos=(0, 0), obj_dim=(0, 0)):
    """
    Hex cube coords to pixel display coords
    :param cube:
    :param screen_size_m:
    :param ppm:
    :param camera_pos:
    :param obj_dim:
    :return:
    """
    cart = cube_coords_to_cartesian(cube)
    disp = real_coords_to_disp_coords(cart, screen_size_m, ppm, camera_pos, obj_dim)
    return disp


def wall_pair_to_wall_points(wall_pair):
    """
    Given [a len-2 tuple of len-3 tuples (two cube coordinates) representing two
    adjacent hex tiles that have a wall between them], find the cartesian
    coordinates for the two endpoints of the wall, in units of hex height (ie
    hex flat-to-flat length)
    :param wall_pair:
    :return:
        len-2 tuple of len-2 tuple
    """
    def is_kinda_in(pt, pt_list):
        for point in pt_list:
            is_pt = False not in [abs(pt[idx]-point[idx]) < 1e-5
                                  for idx in range(len(pt))]
            if is_pt:
                return True
        return False

    cartesian1 = cube_coords_to_cartesian(wall_pair[0])
    cartesian2 = cube_coords_to_cartesian(wall_pair[1])
    verts1 = all_vertices(cartesian1, flat_to_flat=1)
    verts2 = all_vertices(cartesian2, flat_to_flat=1)
    endpts = [vert for vert in verts1 if is_kinda_in(vert, verts2)]

    return tuple(endpts)


def all_vertices(center, flat_to_flat):
    """
    Return a len-6 list of all vertex locations for a hexagon located at center,
    with a given flat-to-flat size
    :param center:
        cartesian, in non-pixel units
    :param flat_to_flat:
    :return:
    """
    size = flat_to_flat/np.sqrt(3)
    verts = []
    for i in range(6):
        angle_deg = 60.0 * i
        angle_rad = np.pi / 180.0 * angle_deg
        verts.append((center[0] + size * np.cos(angle_rad),
                      center[1] + size * np.sin(angle_rad)))
    return verts


def cartesian_dist(a, b):
    return np.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)


class Coordinate:
    """
    Represents a single point on the board, in any of three coordinate systems:
    "Cartesian Pixels": Coordinate system centered in the middle of the screen,
                        with x to the right and y upward, units of pixels
    "Pygame Pixels"   : Centered at the top left of the screen, with x to the
                        right and y downward, in units of pixels
    "Cube Coordinates": Centered in the middle of the screen, with x upward-and-
                        to-the-right at a 30 degree angle (ie, along the
                        flat-to-flat direction of the hexes) and y directly
                        upward, in units of hexagon flat-to-flat length ("h")
    "Hex Coordinates":  Same as Cube, but rounded to the nearest integer values.
                        Ie, the cube coordinate of the nearest hex center.
    """
    SIZE_PX = np.array([829, 863])
    PPH = 71.5
    CUBE_TO_CPIX = PPH * np.array(
        [[np.sqrt(3)/2, 0.0],
         [0.5,          1.0]]
    )
    CPIX_TO_CUBE = np.linalg.inv(CUBE_TO_CPIX)
    EQ_TOL = 1e-6

    def __init__(self, cube, cpix, pgpix):
        self.cube = cube
        self.cpix = cpix
        self.pgpix = pgpix
        self.hex = Coordinate.get_nearst_hex(cube)

    @classmethod
    def from_cube(cls, cube):
        cpix = cls.CUBE_TO_CPIX.dot(cube)
        pgpix = cls.cpix_to_pgpix(cpix)
        return cls(cube, cpix, pgpix)

    @classmethod
    def from_cpix(cls, cpix):
        cube = cls.CPIX_TO_CUBE.dot(cpix)
        pgpix = cls.cpix_to_pgpix(cpix)
        return cls(cube, cpix, pgpix)

    @classmethod
    def from_pgpix(cls, pgpix):
        cpix = cls.pgpix_to_cpix(pgpix)
        cube = cls.CPIX_TO_CUBE.dot(cpix)
        return cls(cube, cpix, pgpix)

    @classmethod
    def from_hex(cls, hex):
        return Coordinate.from_cube(np.array(hex))

    def get_cpix(self):
        return self.cpix

    def get_pgpix(self):
        return self.pgpix

    @staticmethod
    def get_nearst_hex(cube):
        """
        Return the integer cube coordinate of the center of the hex containing
        this float cube coordinate
        :param cube:
        :return:
        """
        cube_z = -np.sum(cube)
        rx = np.round(cube[0])
        ry = np.round(cube[1])
        rz = np.round(cube_z)

        x_diff = abs(rx - cube[0])
        y_diff = abs(ry - cube[1])
        z_diff = abs(rz - cube_z)

        if x_diff > y_diff and x_diff > z_diff:
            rx = -ry-rz
        elif y_diff > z_diff:
            ry = -rx-rz
        else:
            rz = -rx-ry

        return int(rx), int(ry)

    @staticmethod
    def pgpix_to_cpix(pgpix):
        x = pgpix[0] - Coordinate.SIZE_PX[0] / 2
        y = Coordinate.SIZE_PX[1] / 2 - pgpix[1]
        return np.array([x, y])

    @staticmethod
    def cpix_to_pgpix(cpix):
        x = cpix[0] + Coordinate.SIZE_PX[0] / 2
        y = Coordinate.SIZE_PX[1] / 2 - cpix[1]
        return np.array([x, y])

    def pgpix_dist_to(self, other):
        return np.sqrt((self.pgpix[0] - other.pgpix[0])**2
                       + (self.pgpix[1] - other.pgpix[1])**2)

    def cpix_dist_to(self, other):
        return np.sqrt((self.cpix[0] - other.cpix[0])**2
                       + (self.cpix[1] - other.cpix[1])**2)

    def cube_dist_to(self, other):
        return self.cpix_dist_to(other) / self.PPH

    def mag_cpix(self):
        """
        Distance from the center of the screen in pixels
        """
        return np.sqrt(self.cpix[0] ** 2 + self.cpix[1] ** 2)

    def mag_cube(self):
        """
        Distance the center of the screen in hex flat-to-flat units
        """
        return self.mag_cpix() / self.PPH

    def mag_pgpix(self):
        """
        Distance from the upper left corner in pixels
        """
        return np.sqrt(self.pgpix[0] ** 2 + self.pgpix[1] ** 2)

    def __eq__(self, other):
        return self.cpix_dist_to(other) < Coordinate.EQ_TOL

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        # Round to 5th place to make sure equal coords hash to the same thing
        return hash(round(self.mag_cpix(), 5))


def rot_mat_2d(theta):
    """
    Return a rotation matrix that rotates theta radians counter-clockwise
    :param theta:
    :return:
    """
    return np.array([[np.cos(theta), -np.sin(theta)],
                     [np.sin(theta), np.cos(theta)]])


if __name__=='__main__':
    cube = np.array([1, 3])
    c_from_cube = Coordinate.from_cube(cube)
    print(c_from_cube.cpix)
    print(c_from_cube.hex)

    cpix = np.array([61.92081637, 250.25])
    c_from_cpix = Coordinate.from_cpix(cpix)
    print(c_from_cpix.cube)
    print(c_from_cpix.hex)

    pgpix = np.array([829/2, 863/2 - 5])
    c_from_pgpix = Coordinate.from_pgpix(pgpix)
    print(c_from_pgpix.cube)
    print(c_from_pgpix.hex)

    c1 = Coordinate.from_cpix(np.array([101.123456, 0]))
    c2 = Coordinate.from_cpix(np.array([101.12345701, 0]))
    print("c1 == c2? %s" % (c1 == c2))
    print(hash(c1))
    print(hash(c2))

    s = set()
    s.add(c1)
    print(c2 in s)

    # cart_pix = np.array([50, 50])
    # pph = 50
    # print(cartesian_pix_to_cube(cart_pix, pph))
    # tile1 = (0, 0, 0)
    # tile2 = (1, -1, 0)
    # wall_segment = wall_pair_to_wall_points((tile1, tile2))
    # print(wall_segment)
    #
    # los_line = (
    #     cube_coords_to_cartesian(tile1),
    #     cube_coords_to_cartesian((1, -2, 1))
    # )
    #
    # no_los = isc.do_intersect(los_line[0], los_line[1], wall_segment[0], wall_segment[1])
    # print('has_los: %s' % (not no_los))

