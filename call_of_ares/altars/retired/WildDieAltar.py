from call_of_ares.abstract.Altar import Altar
import os


class WildDieAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = 'Major Altar: Use any die for any action'
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3
        self.valid_dice = {'WHITE', 'BLUE', 'RED', 'YELLOW', 'GREEN', 'PINK'}

        # Create and link the graphic
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'major_altar.png'),
            os.path.join(self.GRAPHIC_DIR, 'wild_die_altar_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'wild_die_altar_used.png')
        )

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_altars else ''
        return ('%s%s\n'
                '\n'
                'Use any die for any action.'
                % (self.NAME, used_str))

    def _use(self):
        valid_dice = self.player.get_valid_dice(self.dice_validity)
        validated_input = self.ui.prompt_from_list(
            valid_dice,
            'Your Dice:',
            '(%s): Select a die to use for ANY action' % self.NAME,
            cancel_effect=None
        )
        if validated_input is not None:
            die = valid_dice[validated_input]
            result = die.use(roll_types={
                'MOVE', 'SEARCH_CROWN', 'SEARCH_ARTIFACT', 'ATTACK',
                'SEARCH_ALTAR', 'MINOR_POWER', 'MAJOR_POWER'
            })
            if result >= 0:
                self.consume()

    def dice_validity(self, die):
        return die in self.player.ready_pool and die.NAME in self.valid_dice
