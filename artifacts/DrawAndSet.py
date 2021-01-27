from Artifact import Artifact


class DrawAndSet(Artifact):
    def __init__(self, master, ui, player):
        super().__init__(master, ui, player)
        self.NAME = 'DrawAndSet'
        self.text = 'Draw a die and set it to any value'
        self.PHASE = 'PLAYER_ACTION'

    def use(self):
        drawn = self.player.draw_dice(1)
        for die in drawn:
            value = self.ui.prompt_set_die(die)
            die.set_value(value)
        self.spend()


