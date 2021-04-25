from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.MovementToken import MovementToken
from call_of_ares.tokens.RerollToken import RerollToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken


class GainMiscTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 1
        self.text = ('Artifact: Gain %i MOVEMENT token, %i REROLL token, and \n'
                    '       %i DIE ROLL PLUS ONE token'
                     % (self.N_TOKENS, self.N_TOKENS, self.N_TOKENS))

    def use(self):
        self.player.add_token(MovementToken, self.N_TOKENS)
        self.player.add_token(DieRollPlusOneToken, self.N_TOKENS)
        self.player.add_token(RerollToken, self.N_TOKENS)
        self.consume()
        return 1
