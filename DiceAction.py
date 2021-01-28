class DiceAction:
    def __init__(self, player):
        if player is not None:
            self.master = player.master
            self.ui = player.ui
        else:
            self.master = None
            self.ui = None
        self.player = player
        self.PHASE = 'DICE_ACTION'

    def use(self, die):
        pass

    def get_valid_dice(self):
        pass
