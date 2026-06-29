import os
from call_of_ares.abstract.Artifact import Artifact

# Retired this in favor of "DrawAndSet" because it's hard to get the viking to
# be able to use the delayed effect of this one
class DrawAndSet(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.draw_str = "Draw a die"
        self.set_str = ("Once this turn, after you roll, set  a die to"
                                 " any value")
        self.text = ('Artifact: Draw a die. Set a die to any value.')
        self.PHASE = 'PLAYER_ACTION'
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'flipper_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'flipper_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        if self.PHASE == "FAILED_ROLL":
            descr = "%s." % self.set_str
        else:
            descr = "%s. %s." % (self.draw_str, self.set_str)
        return ('%s%s\n'
                '\n'
                '%s'
                % (self.NAME, used_str, descr))

    def _use(self):
        self.primary_use()

    def primary_use(self):
        self.player.draw_dice(1)
        self.player.end_turn_functions.append(self.consume_at_end_of_turn)
        self.PHASE = 'FAILED_ROLL'
        self.text = ('Artifact: %s.' % self.set_str)
        self._use = self.secondary_use  # wacky but it works

    def secondary_use(self, die):
        value = self.ui.prompt_set_die(die, cancel_effect=None)
        if value is not None:
            die.set_value(value)
            self.consume()

    def consume_at_end_of_turn(self):
        if self in self.player.artifacts:
            self.consume()

    # Functions that any FAILED_ROLL Action needs:
    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die color is valid
        return None

    def consume(self):
        # Override to set the text and phase back to the originals so that when
        # you hover the used artifact, you get the full original description
        self.PHASE = "PLAYER_ACTION"
        self.text = ('Artifact: %s. %s.' % (self.draw_str,
                                            self.set_str))
        self._use = self.primary_use  # reset for viking?
        super().consume()