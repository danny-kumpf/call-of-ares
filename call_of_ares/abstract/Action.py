class Action:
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
        self.is_restricted = False
        self.text = None

    def use(self, *args):
        pass


