from AbstractHero import AbstractHero
from TargetingInfo import TargetingInfo
from ScoutToken import ScoutToken


class Aztec(AbstractHero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'AZTEC'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 10
        self.MOVES = (1, 2, 3, 4, 5, 6)
        self.RED = 1
        self.BLUE = 1
        self.YELLOW = 1
        self.GREEN = None
        self.MINOR_POWER = 'ATLATL'
        self.MAJOR_POWER = 'SCOUTING'
        self.health = self.BASE_HEALTH
        self.is_alive = True

    def minor_power(self, die):
        target_info = TargetingInfo(self.position, [3, 4, 5],
                                    linear=True,
                                    los=True,
                                    target_type=AbstractHero)
        resolved = False
        for i in range(2):
            this_res = self.attack(die, target_info, self.YELLOW)
            resolved = resolved or this_res
        return resolved

    def major_power(self, die):
        roll = die.get_value()
        n_tokens = roll + 2
        st = next((x for x in self.player.actions
                  if isinstance(x, ScoutToken)), None)
        if st is None:
            self.player.actions.append(ScoutToken(self.player, n_tokens))
        else:
            st.add_tokens(n_tokens)
        self.ui.display_scout_tokens(roll, n_tokens)
        return True


