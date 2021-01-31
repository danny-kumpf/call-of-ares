from call_of_ares.abstract.Consumable import Consumable


class Artifact(Consumable):

    def __init__(self, player):
        super().__init__(player)
        self.NAME = None
        self.text = None
        self.PHASE = None

    def use(self):
        # Subclasses must implement
        pass

    def consume(self):
        self.player.artifacts.remove(self)
        self.player.used_artifacts.append(self)

