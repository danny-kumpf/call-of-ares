
class AbstractPower:

    def __init__(self):
        self.TYPE = None  # minor or major
        self.RANGE = None
        self.IS_LINEAR = None
        self.COST = None

    def use(self):
        pass
