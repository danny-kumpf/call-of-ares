import random


class Blessing:

    OPTIONS = (
        'Blessing1',
        'Blessing2',
        'Blessing3',
        'Blessing4',
        'Blessing5',
        'Blessing6',
        'Blessing7',
        'Blessing8',
    )
    N_OPT = len(OPTIONS)

    def __init__(self):
        idx = random.randrange(self.N_OPT)
        self.TEXT = self.OPTIONS[idx]

    def use(self):
        pass
