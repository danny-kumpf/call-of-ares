from call_of_ares.abstract.Altar import Altar
from call_of_ares.tokens.MovementToken import MovementToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
import os


class TokenAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.N_MV_TOKENS = 3
        self.N_DR_TOKENS = 3
        self.text = ('Major Altar: Gain %i MOVEMENT TOKENS and'
                     ' %i DIE ROLL PLUS ONE TOKENS') % (self.N_MV_TOKENS,
                                                        self.N_DR_TOKENS)
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'major_altar.png'),
            os.path.join(self.GRAPHIC_DIR, 'token_altar_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'token_altar_used.png')
        )

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_altars else ''
        return ('%s%s\n'
                '\n'
                'Gain %s DIE ROLL PLUS ONE TOKENS and %i MOVEMENT TOKENS.'
                % (self.NAME, used_str, self.N_DR_TOKENS, self.N_MV_TOKENS))

    def _use(self):
        self.player.add_token(MovementToken, self.N_MV_TOKENS)
        self.player.add_token(DieRollPlusOneToken, self.N_DR_TOKENS)
        self.consume()
        return 1
