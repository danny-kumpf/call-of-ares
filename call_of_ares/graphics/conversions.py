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
    # For whatever reason we need these pixel offsets to center things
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

if __name__=='__main__':
    tile1 = (0, 0, 0)
    tile2 = (1, -1, 0)
    wall_segment = wall_pair_to_wall_points((tile1, tile2))
    print(wall_segment)

    los_line = (
        cube_coords_to_cartesian(tile1),
        cube_coords_to_cartesian((1, -2, 1))
    )

    no_los = isc.do_intersect(los_line[0], los_line[1], wall_segment[0], wall_segment[1])
    print('has_los: %s' % (not no_los))

