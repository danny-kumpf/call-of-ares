import numpy as np


class Coordinate:
    """
    Represents a single point on the board, in any of four coordinate systems:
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
    SIZE_PX = np.array([829, 863])  # size of board bounding rect in pixels
    PPH = 71.5  # pixel flat-to-flat length of each hexagon tile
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
        Distance from the center of the screen in hex flat-to-flat units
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