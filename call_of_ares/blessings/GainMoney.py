from call_of_ares.abstract.Blessing import Blessing


class GainMoney(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Gain $1'
        self.PHASE = 'NONE'
        self.N_MONEY = 1
        self.PURCHASER = True
        self.link_graphic('blessing_gain_money.png')

    def get_description(self):
        return ('%s\n'
                '\n'
                'Gain $1.'
                % (self.NAME))

    def _use(self):
        # Note: blessing will never show up because its phase is 'NONE'
        self.player.money += self.N_MONEY
        self.ui.display_gain_money(self.N_MONEY, self.player)
        self.consume()
