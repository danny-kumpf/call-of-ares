from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
from call_of_ares.abstract.MajorPower import MajorPower


class EfficientSkills(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.NAME = 'EFFICIENT SKILLS'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.MOD = 2

    def get_description(self):
        return ('(%s) %s\n'
                '\n'
                'Add %i to the die roll, and gain that many DIE ROLL PLUS ONE'
                ' Tokens. Then, draw a die.'
                % (self.hero.NAME, self.NAME, self.MOD))

    def _use(self, die):
        drawn = self.player.draw_dice(1)
        if len(drawn) > 0:
            drawn[0].set_is_drawn(True)
        roll, unused = die.perform_roll(self.roll_type, allow_fail=False)
        n_tokens = roll + self.MOD
        self.player.add_token(DieRollPlusOneToken, n_tokens)

        return 1  # can't fail this
