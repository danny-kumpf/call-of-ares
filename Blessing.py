import random
from Consumable import Consumable

class Blessing(Consumable):

    def __init__(self, player):
        super().__init__(player)

    def use(self, *args):
        pass

    def consume(self):
        self.player.actions.remove(self)
        self.player.used_blessings.append(self)
