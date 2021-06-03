from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
import os


class GainDieRollTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 2
        self.text = 'Artifact: Gain %i DIE ROLL PLUS ONE TOKENS' % self.N_TOKENS
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'gain_die_roll_tokens_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'gain_die_roll_tokens_used.png'))

    def get_description(self):
        return ('%s\n'
                '\n'
                'Gain %i DIE ROLL PLUS ONE TOKENS.'
                % (self.NAME, self.N_TOKENS))

    def _use(self):
        self.player.add_token(DieRollPlusOneToken, self.N_TOKENS)
        self.consume()
        return 1

