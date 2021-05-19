from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.CycleDieToken import CycleDieToken


class GainCycleTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 2
        self.text = 'Artifact: Gain %i CYCLE DIE tokens' % self.N_TOKENS

    def _use(self):
        self.player.add_token(CycleDieToken, self.N_TOKENS)
        self.consume()
        return 1
