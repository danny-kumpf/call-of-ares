from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.CycleDieToken import CycleDieToken
import os


class GainCycleTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 2
        self.text = 'Artifact: Gain %i CYCLE DIE tokens' % self.N_TOKENS
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'gain_cycle_die_tokens_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'gain_cycle_die_tokens_used.png'))

    def get_description(self):
        return ('%s\n'
                '\n'
                'Gain %i CYCLE DIE TOKENS.'
                % (self.NAME, self.N_TOKENS))

    def _use(self):
        self.player.add_token(CycleDieToken, self.N_TOKENS)
        self.consume()
        return 1
