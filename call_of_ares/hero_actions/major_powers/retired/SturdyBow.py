from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MajorPower import MajorPower


class SturdyBow(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [3, 4]
        self.NAME = 'STURDY BOW'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def _use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [4],
                                    self.hero.attack.target_validity,
                                    linear=False,
                                    los=False,
                                    wrap=False)
        result = 0
        for i in range(len(self.required_roll)):
            cancel_effect = None if i == 0 else 'END'
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=self.required_roll[i],
                                            roll_type=self.roll_type,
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
