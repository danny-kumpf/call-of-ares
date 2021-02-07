from call_of_ares.abstract.Altar import Altar
from call_of_ares.misc.MovementToken import MovementToken


class MovementAltar(Altar):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'MovementAltar'
        self.text = 'Major Altar: Gain 5 Movement Tokens'
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 2

    def use(self):
        n_tokens = 5
        mt = next((x for x in self.player.tokens
                   if isinstance(x, MovementToken)), None)
        if mt is None:
            self.player.tokens.append(
                MovementToken(self.player, n_tokens))
        else:
            mt.add_tokens(n_tokens)
        self.ui.display_gain_tokens(self.player, n_tokens, 'MOVEMENT TOKENS')
        self.consume()
