class Consumable:
    def __init__(self, master, ui, player):
        self.master = master
        self.ui = ui
        self.player = player
        self.PHASE = None

    def use(self):
        pass

    def spend(self):
        """
        What happens to this consumable right after it is used?
        :return:
        """
        pass