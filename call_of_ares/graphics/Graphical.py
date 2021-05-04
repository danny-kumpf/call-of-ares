
class Graphical:
    """
    Abstract base class for graphical objects. These objects have image and
    size members.
    """
    def __init__(self, graphics_master):
        self.grm = graphics_master
        self.master = graphics_master.master
        self.pixel_map = {}
        self.size = None  # subclasses override
        self.image = None  # subclasses override

    def create_pixel_map(self):
        for idx in range(self.size[0]):
            for jdx in range(self.size[1]):
                self.pixel_map[(idx, jdx)] = []