from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.Hero import Hero
from call_of_ares.abstract.MinorPower import MinorPower


class Atlatl(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [7, 7]
        self.hero = hero
        self.NAME = 'ATLATL'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [2, 3, 4, 5],
                                    self.hero.attack.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=False)
        result = 0
        for i in range(len(self.required_roll)):
            cancel_effect = None if i == 0 else 'FAIL'
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=self.required_roll[i],
                                            roll_type='MINOR_POWER',
                                            cancel_effect=cancel_effect)
            if this_res >= 0:
                result = int(result or this_res)
            elif i == 0:
                # first attack was canceled
                result = -1
                break
            else:
                # if the second roll is cancelled (-1), we need to just return
                # whatever the result of the first roll was. So, no-op.
                pass

        return result
