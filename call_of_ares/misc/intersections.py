# Source: https://www.geeksforgeeks.org/check-if-two-given-line-segments-intersect/
# A Python3 program to find if 2 given line segments intersect or not
# This code is contributed by Ansh Riyal


def do_intersect(los_1, los_2, wall_1, wall_2):
    """
    Wrapper of the doIntersect function. Each input is a len-2 list-like of
    float
    """
    return doIntersect(Point(los_1[0], los_1[1]),
                       Point(los_2[0], los_2[1]),
                       Point(wall_1[0], wall_1[1]),
                       Point(wall_2[0], wall_2[1]))


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


def onSegment(p, q, r):
    """
    Given three colinear points p, q, r, the function checks if
    point q lies on line segment 'pr'
    """
    EPS = 1e-10
    within_x = (min(p.x, r.x)-EPS) <= q.x <= (max(p.x, r.x)+EPS)
    within_y = (min(p.y, r.y)-EPS) <= q.y <= (max(p.y, r.y)+EPS)
    return within_x and within_y


def orientation(p, q, r):
    """
    to find the orientation of an ordered triplet (p,q,r)
    function returns the following values:
    0 : Colinear points
    1 : Clockwise points
    2 : Counterclockwise

    See https://www.geeksforgeeks.org/orientation-3-ordered-points/amp/
    for details of below formula.
    """
    val = (float(q.y - p.y) * (r.x - q.x)) - (float(q.x - p.x) * (r.y - q.y))

    EPS = 1e-10
    if val > EPS:
        # Clockwise orientation
        return 1
    elif val < -EPS:
        # Counterclockwise orientation
        return 2
    else:
        # Colinear orientation
        return 0


def doIntersect(p1, q1, p2, q2):
    """
    The main function that returns true if
    the line segment 'p1q1' and 'p2q2' intersect.
    """

    # Find the 4 orientations required for
    # the general and special cases
    o1 = orientation(p1, q1, p2)
    o2 = orientation(p1, q1, q2)
    o3 = orientation(p2, q2, p1)
    o4 = orientation(p2, q2, q1)

    # Special Cases

    # All four points are colinear. For my purposes, zero intersection
    if o1 == 0 and o2 == 0:
        return 'NONE'

    # p1 , q1 and p2 are colinear and p2 lies on segment p1q1
    # Ie, wall endpoint on LoS line
    if (o1 == 0) and onSegment(p1, p2, q1):
        return 'ENDPOINT'

    # p1 , q1 and q2 are colinear and q2 lies on segment p1q1
    # Ie, wall endpoint on LoS line
    if (o2 == 0) and onSegment(p1, q2, q1):
        return 'ENDPOINT'

    # p2 , q2 and p1 are colinear and p1 lies on segment p2q2
    if (o3 == 0) and onSegment(p2, p1, q2):
        print('WARNING: LOS line started on a wall? Check this')
        return '???'

    # p2 , q2 and q1 are colinear and q1 lies on segment p2q2
    if (o4 == 0) and onSegment(p2, q1, q2):
        print('WARNING: LOS line ended on a wall? Check this')
        return '???'

    # General case
    if (o1 != o2) and (o3 != o4):
        return 'INTERSECT'

    # If none of the cases
    return 'NONE'
