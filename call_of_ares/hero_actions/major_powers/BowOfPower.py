from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MajorPower import MajorPower


class BowOfPower(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [6, 5, 5, 4]
        self.NAME = 'BOW OF POWER'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %s\n'
                'Range: 1-3 (LR, LOS)\n'
                '\n'
                'Up to four times, perform an ATTACK.'
                % (self.hero.NAME, self.NAME,
                   '/'.join([str(rr) for rr in self.required_roll])))

    def _use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [1, 2, 3],
                                    self.hero.attack.target_validity,
                                    linear=True,
                                    los=True,
                                    wrap=False)
        result = 0
        for i in range(len(self.required_roll)):
            self.ui.display_bow_of_power(i, self.required_roll)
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
                # if later rolls are cancelled (-1), we need to just return
                # whatever the result of the earlier rolls were.
                break

        return result
