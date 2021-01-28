from Consumable import Consumable


class Artifact(Consumable):

    def __init__(self, player):
        super().__init__(player)
        self.NAME = None
        self.text = None
        self.PHASE = None

    def use(self):
        # Subclasses must implement
        pass

    def spend(self):
        self.player.actions.remove(self)
        self.player.artifacts.remove(self)
        self.player.used_artifacts.append(self)

    def set_player(self, player):
        self.player = player
        self.master = player.master
        self.ui = player.ui

if __name__=='__main__':
    a = Artifact()
    print(a.text)
