from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.MovementToken import MovementToken
from call_of_ares.tokens.RerollToken import RerollToken
import os


class GainMiscTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 1
        self.text = ('Artifact: Gain %i MOVEMENT token and %i REROLL token'
                     % (self.N_TOKENS, self.N_TOKENS))
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'misc_tokens_1_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'misc_tokens_1_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Gain %i MOVEMENT TOKEN and %i REROLL TOKEN.'
                % (self.NAME, used_str, self.N_TOKENS, self.N_TOKENS))

    def _use(self):
        self.player.add_token(MovementToken, self.N_TOKENS)
        self.player.add_token(RerollToken, self.N_TOKENS)
        self.consume()
        return 1
