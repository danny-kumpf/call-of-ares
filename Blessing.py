import random
from Consumable import Consumable

class Blessing(Consumable):

    def __init__(self, player):
        super().__init__(player)

    def use(self):
        pass

    def spend(self):
        self.player.actions.remove(self)
        self.player.used_blessings.append(self)

    def set_player(self, player):
        self.player = player
        self.master = player.master
        self.ui = player.ui