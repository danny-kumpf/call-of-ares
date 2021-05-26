from call_of_ares.abstract.Artifact import Artifact


class DrawAndSet(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Draw a die and set it to any value'
        self.PHASE = 'PLAYER_ACTION'

    def _use(self):
        drawn = self.player.draw_dice(1)
        for die in drawn:
            # User cannot cancel the set action once he's seen the die
            value = self.ui.prompt_set_die(die, cancel_effect='FORCE')
            if value is None:  # turn timed out
                value = 6
            die.set_value(value)
        self.consume()


