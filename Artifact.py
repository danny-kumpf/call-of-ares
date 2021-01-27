from Consumable import Consumable


class Artifact(Consumable):

    def __init__(self, master, ui, player):
        super().__init__(master, ui, player)
        self.NAME = None
        self.text = None
        self.PHASE = None

    def use(self):
        # Subclasses must implement
        pass

    def spend(self):
        self.player.consumables.remove(self)
        self.player.artifacts.remove(self)
        self.player.used_artifacts.append(self)

if __name__=='__main__':
    a = Artifact()
    print(a.text)
