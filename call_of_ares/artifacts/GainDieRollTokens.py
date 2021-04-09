from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken


class GainDieRollTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TOKENS = 3
        self.text = 'Artifact: Gain %i DIE ROLL PLUS ONE TOKENS' % self.N_TOKENS

    def use(self):
        tkn = next((x for x in self.player.tokens
                    if isinstance(x, DieRollPlusOneToken)), None)
        if tkn is None:
            self.player.tokens.append(
                DieRollPlusOneToken(self.player, self.N_TOKENS))
        else:
            tkn.add_tokens(self.N_TOKENS)
        self.ui.display_gain_tokens(self.player, self.N_TOKENS,
                                    'DIE ROLL PLUS ONE TOKENS')
        self.consume()
        return 1

