from call_of_ares.abstract.Artifact import Artifact
import os


class GainMoneyArtifact(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.MONEY = 5
        self.text = 'Artifact: Gain $%i' % self.MONEY
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'gain_money_unused.png'), # TODO
            os.path.join(self.GRAPHIC_DIR, 'gain_money_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Gain $%i'
                % (self.NAME, used_str, self.MONEY))

    def _use(self):
        self.player.money += self.MONEY
        self.ui.display_gain_money(self.MONEY, self.player)
        self.consume()
        return 1