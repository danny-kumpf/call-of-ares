import numpy as np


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

    Vectorized for N input coordinates, but only one camera pos for now.

    :param coords: (Nx2 ndarray)
    :param camera_pos:(2x1)
    :param screen_size_m :(2x1)
    :param ppm: (1x1)
    :param obj_dim :
        Dimensions of the bounding box of this object, in pixels. Used to offset
        the disp coords b/c of the upper left stuff

    """
    Y_OFFSET = -1
    X_OFFSET = 1
    x = (ppm * (coords[0] - camera_pos[0] + screen_size_m[0] / 2)
         - obj_dim[0] / 2
         + X_OFFSET)
    y = (ppm * (screen_size_m[1] / 2 - coords[1] + camera_pos[1])
         - obj_dim[1] / 2
         + Y_OFFSET)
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


if __name__=='__main__':
    cube = (3, 2, -5)
    cube = (0,0,0)
    print(cube_to_disp(cube, (12.3, 11.8), 70, obj_dim=(65, 65)))
