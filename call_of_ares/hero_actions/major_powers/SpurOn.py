from call_of_ares.misc.MovementToken import MovementToken
from call_of_ares.abstract.MajorPower import MajorPower


class SpurOn(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.hero = hero
        self.NAME = 'SPUR ON'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        roll, success = die.perform_roll('MAJOR_POWER')
        if success:
            n_tokens = roll + 2
            mt = next((x for x in self.player.tokens
                       if isinstance(x, MovementToken)), None)
            if mt is None:
                self.hero.player.tokens.append(
                    MovementToken(self.player, n_tokens))
            else:
                mt.add_tokens(n_tokens)
            self.ui.display_movement_tokens(self.player, n_tokens)
        return success

    def get_valid_dice(self):
        return {'GREEN', 'PINK'}
