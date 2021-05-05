
class GroupOfGraphics:
    def __init__(self):
        self.graphics = []
        self.rects = []
        self.names = {}
        self.n = 0

    def add(self, name, graphic, rect):
        self.n += 1
        self.graphics.append(graphic)
        self.rects.append(rect)
        self.names[name] = self.n - 1

    def find(self, graphic):
        try:
            return self.graphics.index(graphic)
        except:
            return -1

    def __getitem__(self, key):
        if isinstance(key, str):
            return self.graphics[self.names[key]], self.rects[self.names[key]]
        else:
            return self.graphics[key], self.rects[key]
