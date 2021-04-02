from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
from call_of_ares.abstract.MajorPower import MajorPower


class EfficientSkills(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.NAME = 'EFFICIENT SKILLS'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        drawn = self.player.draw_dice(1)
        drawn[0].set_is_drawn(True)
        roll, unused = die.perform_roll(self.roll_type, allow_fail=False)
        n_tokens = roll + 1
        est = next((x for x in self.player.tokens
                    if isinstance(x, DieRollPlusOneToken)), None)
        if est is None:
            self.hero.player.tokens.append(
                DieRollPlusOneToken(self.player, n_tokens))
        else:
            est.add_tokens(n_tokens)
        self.ui.display_gain_tokens(self.player,
                                    n_tokens,
                                    'DIE ROLL PLUS ONE TOKENS')

        return 1  # can't fail this
