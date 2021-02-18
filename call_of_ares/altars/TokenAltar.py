from call_of_ares.abstract.Altar import Altar
from call_of_ares.misc.MovementToken import MovementToken
from call_of_ares.misc.EfficientSkillsToken import EfficientSkillsToken
import os


class TokenAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = ('Major Altar: Gain 4 Movement Tokens and'
                     ' 4 Efficient Skills Tokens')
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.sprite_path = os.path.join(
            'graphics', 'board_objects', 'major_altar.png')
        self.link_graphic()

    def use(self):
        n_move_tokens = 4
        mt = next((x for x in self.player.tokens
                   if isinstance(x, MovementToken)), None)
        if mt is None:
            self.player.tokens.append(
                MovementToken(self.player, n_move_tokens))
        else:
            mt.add_tokens(n_move_tokens)
        self.ui.display_gain_tokens(self.player, n_move_tokens,
                                    'MOVEMENT TOKENS')

        n_es_tokens = 4
        est = next((x for x in self.player.tokens
                   if isinstance(x, EfficientSkillsToken)), None)
        if est is None:
            self.player.tokens.append(
                EfficientSkillsToken(self.player, n_es_tokens))
        else:
            est.add_tokens(n_es_tokens)
        self.ui.display_gain_tokens(self.player, n_es_tokens,
                                    'EFFICIENT SKILLS TOKENS')

        self.consume()
