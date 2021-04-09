from call_of_ares.abstract.Blessing import Blessing


class GainMoney(Blessing):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Blessing: Gain $1'
        self.PHASE = 'PLAYER_ACTION'
        self.N_MONEY = 1

    def use(self):
        self.player.money += self.N_MONEY
        self.ui.display_gain_money(self.N_MONEY, self.player)
        self.consume()
