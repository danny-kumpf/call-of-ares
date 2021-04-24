from call_of_ares.abstract.Consumable import Consumable


class Blessing(Consumable):

    def __init__(self, player):
        super().__init__(player)
        self.PURCHASER = False

    def use(self, *args):
        pass

    def consume(self):
        self.player.blessings.remove(self)
        self.player.used_blessings.append(self)
