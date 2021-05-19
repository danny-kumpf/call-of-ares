from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.CycleDieToken import CycleDieToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken


class GainMiscTokens2(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 1
        self.text = ('Artifact: Gain %i CYCLE DIE token and %i DIE ROLL PLUS ONE token'
                     % (self.N_TOKENS, self.N_TOKENS))

    def _use(self):
        self.player.add_token(CycleDieToken, self.N_TOKENS)
        self.player.add_token(DieRollPlusOneToken, self.N_TOKENS)
        self.consume()
        return 1
