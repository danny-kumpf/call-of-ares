from call_of_ares.tokens.MovementToken import MovementToken
from call_of_ares.abstract.MajorPower import MajorPower


class SpurOn(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.NAME = 'SPUR ON'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        drawn = self.player.draw_dice(1)
        drawn[0].set_is_drawn(True)
        roll, unused = die.perform_roll(self.roll_type, allow_fail=False)
        n_tokens = roll + 1
        mt = next((x for x in self.player.tokens
                   if isinstance(x, MovementToken)), None)
        if mt is None:
            self.hero.player.tokens.append(
                MovementToken(self.player, n_tokens))
        else:
            mt.add_tokens(n_tokens)
        self.ui.display_gain_tokens(self.player, n_tokens, 'MOVEMENT TOKENS')

        return 1  # can't fail
