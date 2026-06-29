import os
from call_of_ares.abstract.Artifact import Artifact


class DrawAndSet(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Draw a die. Set a die to any value.'
        self.PHASE = 'PLAYER_ACTION'
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'artifact_draw_and_set.png'),
            os.path.join(self.GRAPHIC_DIR, 'artifact_draw_and_set_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Draw a die. Set a die in your READY POOL to any value.'
                % (self.NAME, used_str))

    def _use(self):
        self.player.draw_dice(1)

        valid_dice = self.player.ready_pool
        set_is_completed = False
        while not set_is_completed:
            validated_input = self.ui.prompt_from_list(
                valid_dice,
                'Your Dice:',
                '(%s): Select a die' % self.NAME,
                cancel_effect="FORCE"
            )
            if validated_input is None:  # timeout
                break

            die = valid_dice[validated_input]
            value = self.ui.prompt_set_die(die, cancel_effect=None)
            if value is not None:
                die.set(value)
                set_is_completed = True

        self.consume()

    def dice_validity(self, die):
        return die in self.player.ready_pool