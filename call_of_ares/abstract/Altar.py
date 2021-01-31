from call_of_ares.abstract.Consumable import Consumable


class Altar(Consumable):

    def __init__(self, player):
        super().__init__(player)
        self.NAME = None
        self.text = None
        self.PHASE = None

    def use(self):
        # Subclasses must implement
        pass

    def consume(self):
        self.player.altars.remove(self)
        self.player.used_altars.append(self)
