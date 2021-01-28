

class Consumable:
    def __init__(self, player):
        if player is not None:
            self.master = player.master
            self.ui = player.ui
        else:
            self.master = None
            self.ui = None
        self.player = player

        # Implemented by subclasses
        self.PHASE = None
        self.text = None

    def use(self):
        pass

    def spend(self):
        """
        What happens to this consumable right after it is used?
        :return:
        
        """
        pass
