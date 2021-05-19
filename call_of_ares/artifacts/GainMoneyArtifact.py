from call_of_ares.abstract.Artifact import Artifact


class GainMoneyArtifact(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.MONEY = 4
        self.text = 'Artifact: Gain $%i' % self.MONEY

    def _use(self):
        self.player.money += self.MONEY
        self.consume()
        return 1