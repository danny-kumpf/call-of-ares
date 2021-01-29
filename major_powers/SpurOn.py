from ScoutToken import ScoutToken


class SpurOn:
    def __init__(self, hero):
        self.required_roll = None
        self.hero = hero
        self.NAME = 'SPUR ON'

    def use(self, die):
        roll = die.get_value()
        n_tokens = roll + 2
        st = next((x for x in self.hero.player.actions
                   if isinstance(x, ScoutToken)), None)
        if st is None:
            self.hero.player.actions.append(
                ScoutToken(self.hero.player, n_tokens))
        else:
            st.add_tokens(n_tokens)
        self.hero.player.ui.display_scout_tokens(roll, n_tokens)
        return 1  # TODO: allow user to fail
