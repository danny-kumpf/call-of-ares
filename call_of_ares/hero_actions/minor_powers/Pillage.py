from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.tokens.CycleDieToken import CycleDieToken
from call_of_ares.tokens.MovementToken import MovementToken
from call_of_ares.tokens.RerollToken import RerollToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken


class Pillage(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'PILLAGE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.N_MONEY = 1
        self.N_RR = 1
        self.N_DRP1 = 1
        self.N_MV = 1
        self.N_CYC = 1

    def get_description(self):
        return ('(%s) %s\n'
                'Roll: %i\n'
                '\n'
                'Gain $%i, %i REROLL Token, %i DIE ROLL PLUS ONE Token, %i'
                ' CYCLE DIE Token, and %i MOVEMENT Token.'
                % (self.hero.NAME, self.NAME, self.required_roll, self.N_MONEY,
                   self.N_RR, self.N_DRP1, self.N_CYC, self.N_MV))

    def _use(self, die):
        """
        Re-use an artifact you've used this game. Gain a Cycle Die Token.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type, self.required_roll)
        if result:
            self.player.add_token(MovementToken, self.N_MV)
            self.player.add_token(CycleDieToken, self.N_CYC)
            self.player.add_token(RerollToken, self.N_RR)
            self.player.add_token(DieRollPlusOneToken, self.N_DRP1)
            self.player.money += self.N_MONEY
            self.ui.display_gain_money(self.N_MONEY, self.player)

        return result
