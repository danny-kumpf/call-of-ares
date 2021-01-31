from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.AbstractHero import AbstractHero
from call_of_ares.abstract.MinorPower import MinorPower


class Atlatl(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [1, 1]
        self.hero = hero
        self.NAME = 'ATLATL'
        self.text = '%s: Use this die for %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        target_info = TargetingInfo(self.hero.position, [3, 4, 5],
                                    linear=True,
                                    los=True,
                                    target_type=AbstractHero)
        resolved = 0
        for i in range(len(self.required_roll)):
            this_res = self.hero.attack.use(die,
                                            target_info,
                                            self.required_roll[i],
                                            'MINOR_POWER')
            if this_res >= 0:
                resolved = int(resolved or this_res)
            elif i == 0:
                # first attack was canceled
                resolved = this_res
                break

        return resolved
