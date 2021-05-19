from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.RerollToken import RerollToken


class GainRerollTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 2
        self.text = 'Artifact: Gain %i REROLL TOKENS' % self.N_TOKENS

    def _use(self):
        self.player.add_token(RerollToken, self.N_TOKENS)
        self.consume()
        return 1
