from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.dice.RedDie import RedDie
from call_of_ares.dice.BlueDie import BlueDie


class DrawAndGain(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Draw a die. You may gain a RED or BLUE die.'
        self.PHASE = 'PLAYER_ACTION'
        self.choices = {
            0: 'Gain a RED die and place it in your spent pool',
            1: 'Gain a BLUE die and place it in your spent pool',
            2: 'Do not gain any die'
        }

    def _use(self):
        self.player.draw_dice(1)
        choice = self.ui.prompt_consumable_choice(self.choices,
                                                  cancel_effect='FORCE')
        if choice is None:  # turn timed out
            choice = 0
        if choice == 0:
            self.player.add_die(RedDie(None))
        else:
            self.player.add_die(BlueDie(None))
        self.consume()
