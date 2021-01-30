from ScoutToken import ScoutToken
from actions.MajorPower import MajorPower


class SpurOn(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.hero = hero
        self.NAME = 'SPUR ON'
        self.text = '%s: Use this die for %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        roll, success = die.perform_roll('MAJOR_POWER')
        if success:
            n_tokens = roll + 2
            st = next((x for x in self.hero.player.actions
                       if isinstance(x, ScoutToken)), None)
            if st is None:
                self.hero.player.actions.append(
                    ScoutToken(self.hero.player, n_tokens))
            else:
                st.add_tokens(n_tokens)
            self.hero.player.ui.display_scout_tokens(roll, n_tokens)
        return success

    def get_valid_dice(self):
        return {'GREEN', 'PINK'}
