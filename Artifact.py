import random

class Artifact:

    OPTIONS = (
        'Artifact1',
        'Artifact2',
        'Artifact3',
        'Artifact4',
    )
    N_OPT = len(OPTIONS)

    def __init__(self):
        idx = random.randrange(self.N_OPT)
        self.TEXT = self.OPTIONS[idx]

    def use(self):
        pass

if __name__=='__main__':
    a = Artifact()
    print(a.TEXT)
