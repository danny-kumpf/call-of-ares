from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.CycleDieToken import CycleDieToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
import os


class GainMiscTokens2(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 1
        self.text = ('Artifact: Gain %i CYCLE DIE token and %i DIE ROLL PLUS ONE token'
                     % (self.N_TOKENS, self.N_TOKENS))
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'misc_tokens_2_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'misc_tokens_2_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Gain %i CYCLE DIE TOKEN and %i DIE ROLL PLUS ONE TOKEN.'
                % (self.NAME, used_str, self.N_TOKENS, self.N_TOKENS))

    def _use(self):
        self.player.add_token(CycleDieToken, self.N_TOKENS)
        self.player.add_token(DieRollPlusOneToken, self.N_TOKENS)
        self.consume()
        return 1
