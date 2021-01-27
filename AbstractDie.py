from Consumable import Consumable


class AbstractDie(Consumable):
    def __init__(self, master, ui, player):
        super().__init__(master, ui, player)
        self.PHASE = 'PLAYER_ACTION'

        # Subclasses implement these
        self.NAME = None
        self.PURCHASE_COST = None
        self.FAIL_MONEY = None
        self.SUCCESS_MONEY = None
        self.text = None
        self.set_to = None

    def use(self):
        pass

    def spend(self):
        """
        What happens to dice right after they are used?
        :return:
        """
        self.set_to = None
        self.set_text()
        self.player.consumables.remove(self)
        self.player.drawn.remove(self)
        self.player.discard.append(self)
        # TODO: something with money

    def set_value(self, value):
        self.set_to = value
        self.set_text()

    def set_text(self):
        val = '' if self.set_to is None else '(Value = %i)' % self.set_to
        self.text = '%s Die%s' % (self.NAME, val)
