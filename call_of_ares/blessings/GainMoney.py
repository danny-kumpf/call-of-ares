from call_of_ares.abstract.Blessing import Blessing


class GainMoney(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'NONE'
        self.PURCHASER = True
        self.link_graphic('blessing_gain_money.png')
        self.text = ('Blessing: Gain $1 for each of your heroes in the MONEY'
                     ' ZONE')

    def get_n_money(self):
        if self.player is None:
            return 'NA'
        return sum([self.master.board.money_for_standing_on(hero.position)
                    for hero in self.player.heroes])

    def get_description(self):
        return ('%s\n'
                'In ZONE: %s/2\n'
                '\n'
                'Gain an additional $1 for each of your heroes in the MONEY'
                ' ZONE (used automatically at end of turn).'
                % (self.NAME, self.get_n_money()))

    def _use(self):
        # Note: blessing will never show up because its phase is 'NONE'
        self.player.money += self.get_n_money()
        self.ui.display_gain_money(self.get_n_money(), self.player)
        self.consume()
