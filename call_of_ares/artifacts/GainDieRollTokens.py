from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.DieRollPlusOneToken import DieRollPlusOneToken


class GainDieRollTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Artifact: Gain 3 DIE ROLL PLUS ONE tokens'

    def use(self):
        n_tokens = 3
        tkn = next((x for x in self.player.tokens
                    if isinstance(x, DieRollPlusOneToken)), None)
        if tkn is None:
            self.player.tokens.append(
                DieRollPlusOneToken(self.player, n_tokens))
        else:
            tkn.add_tokens(n_tokens)
        self.ui.display_gain_tokens(self.player, n_tokens,
                                    'DIE ROLL PLUS ONE TOKENS')
        self.consume()

