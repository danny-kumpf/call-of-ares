from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.MovementToken import MovementToken
import os


class GainMovementTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 2
        self.text = 'Artifact: Gain %i MOVEMENT tokens' % self.N_TOKENS
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'gain_move_tokens_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'gain_move_tokens_used.png'))

    def get_description(self):
        return ('%s\n'
                '\n'
                'Gain %i MOVEMENT TOKENS.'
                % (self.NAME, self.N_TOKENS))

    def _use(self):
        self.player.add_token(MovementToken, self.N_TOKENS)
        self.consume()
        return 1
