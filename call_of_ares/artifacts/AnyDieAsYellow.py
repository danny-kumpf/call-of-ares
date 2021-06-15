from call_of_ares.abstract.Artifact import Artifact
import os


class AnyDieAsYellow(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Artifact: Use any die for a MINOR_POWER or ALTAR roll'
        self.valid_dice = {'WHITE', 'RED', 'BLUE', 'YELLOW', 'GREEN', 'PINK'}
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'any_die_as_minor_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'any_die_as_minor_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Use any die for a MINOR POWER or SEARCH ALTAR roll.'
                % (self.NAME, used_str))

    def _use(self):
        valid_dice = self.player.get_valid_dice(self.dice_validity)
        validated_input = self.ui.prompt_from_list(
            valid_dice,
            'Your Dice:',
            '(%s): Select a die' % self.NAME,
            cancel_effect=None
        )
        result = -1
        if validated_input is not None:
            die = valid_dice[validated_input]
            result = die.use(roll_types={'SEARCH_ALTAR', 'MINOR_POWER'})
            if result >= 0:
                self.consume()
        return result

    def dice_validity(self, die):
        return (die in self.player.ready_pool
                and die.NAME in self.valid_dice
                and not die.is_being_used)

