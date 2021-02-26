from call_of_ares.misc.EfficientSkillsToken import EfficientSkillsToken
from call_of_ares.abstract.MinorPower import MinorPower


class EfficientSkills(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.NAME = 'EFFICIENT SKILLS'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        roll, success = die.perform_roll(self.roll_type)
        if success:
            n_tokens = roll + 1
            est = next((x for x in self.player.tokens
                        if isinstance(x, EfficientSkillsToken)), None)
            if est is None:
                self.hero.player.tokens.append(
                    EfficientSkillsToken(self.player, n_tokens))
            else:
                est.add_tokens(n_tokens)
            self.ui.display_gain_tokens(self.player,
                                        n_tokens,
                                        'EFFICIENT SKILLS TOKENS')
        return success
