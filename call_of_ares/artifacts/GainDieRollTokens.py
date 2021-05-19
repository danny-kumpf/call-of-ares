from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken


class GainDieRollTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 2
        self.text = 'Artifact: Gain %i DIE ROLL PLUS ONE TOKENS' % self.N_TOKENS

    def _use(self):
        self.player.add_token(DieRollPlusOneToken, self.N_TOKENS)
        self.consume()
        return 1

