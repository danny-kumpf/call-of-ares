from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower


class Atlatl(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [4, 4]
        self.NAME = 'ATLATL'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i/%i\n'
                'Range: 2-5 (LR, LOS)\n'
                '\n'
                'Twice, perform an ATTACK.'
                % (self.hero.NAME, self.NAME, self.required_roll[0],
                   self.required_roll[1]))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [2, 3, 4, 5],
                             self.hero.attack.target_validity,
                             linear=True,
                             los=True,
                             wrap=False)

    def _use(self, die):
        result = 0
        for i in range(len(self.required_roll)):
            cancel_effect = None if i == 0 else 'END'
            target_info = self.get_target_info()
            self.ui.display_range(target_info, targeting=True)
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
