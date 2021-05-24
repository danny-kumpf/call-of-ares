from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.abstract.MinorPower import MinorPower


class DrawAndMinorPower(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = ('Artifact: Draw a die. Once this turn, you may use a RED\n'
                     '       or BLUE die for a Minor Power.')
        self.PHASE = 'PLAYER_ACTION'

    def _use(self):
        self.player.draw_dice(1)
        self.player.end_turn_functions.append(self.consume_at_end_of_turn)
        self.PHASE = 'DICE_ACTION'
        self.text = ('Artifact: Once this turn, you may use a RED\n'
                     '       or BLUE die for a Minor Power.')
        self.use = self.secondary_use  # wacky but it works

    def secondary_use(self, die):
        action = self.master.get_action(self.player,
                                        self.action_validity,
                                        cancel_effect=None)
        if action is None:
            result = -1
        else:
            result = action.use(die)
            if result >= 0:
                self.consume()
        return result

    def get_valid_dice(self):
        return {'RED', 'BLUE'}

    def action_validity(self, action):
        return isinstance(action, MinorPower) and not action.is_restricted

    def consume_at_end_of_turn(self):
        if self in self.player.artifacts:
            self.consume()

