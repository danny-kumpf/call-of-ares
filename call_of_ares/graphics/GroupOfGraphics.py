
class GroupOfGraphics:
    def __init__(self):
        self.graphics = []
        self.rects = []
        self.names = []
        self.dict = {}
        self.n = 0

    def add(self, name, graphic, rect):
        self.n += 1
        self.graphics.append(graphic)
        self.rects.append(rect)
        self.names.append(name)
        self.dict[name] = self.n - 1

    def remove(self, name):
        try:
            idx = self.dict.pop(name)
            removed = self.graphics.pop(idx)
            self.rects.pop(idx)
            self.names.pop(idx)
            self.n -= 1
            return removed
        except KeyError:
            return None


    def find(self, graphic):
        try:
            return self.graphics.index(graphic)
        except:
            return -1

    def clear(self, parent):
        for item in self.graphics:
            item.parents.remove(parent)
        self.graphics = []
        self.rects = []
        self.names = []
        self.dict = {}
        self.n = 0

    def __getitem__(self, key):
        if isinstance(key, str):
            return self.graphics[self.dict[key]], self.rects[self.dict[key]]
        else:
            return self.graphics[key], self.rects[key]


class InnerGraphic:
    def __init__(self, name, graphic, rect):
        self.graphic = graphic
        self.rect = rect
        self.name = name
