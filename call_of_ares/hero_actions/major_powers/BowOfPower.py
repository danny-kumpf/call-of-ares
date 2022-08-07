from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MajorPower import MajorPower


class BowOfPower(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [6, 5, 4, 3]
        self.range = [[1, 2], [2, 3], [3, 4], [4, 5]]
        self.NAME = 'BOW OF POWER'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        required_str = '/'.join([' %d ' % rr for rr in self.required_roll])
        range_str = '/'.join(['-'.join([str(r) for r in rng]) for rng in self.range])
        return ('(%s) %s\n'
                ' Roll: %s\n'
                'Range: %s \n'
                '       (NLR)\n'
                '\n'
                'Up to four times, perform an ATTACK.'
                % (self.hero.NAME, self.NAME, required_str, range_str))

    def get_target_info(self, i=0):
        if i >= len(self.required_roll):
            raise IndexError('Expected input i < %i' % len(self.required_roll))
        return TargetingInfo(self.hero.position,
                             self.range[i],
                             self.hero.attack.target_validity,
                             linear=False,
                             los=False,
                             wrap=False)

    def _use(self, die):
        result = 0
        n_attempted_hits = 0
        for i in range(len(self.required_roll)):
            self.ui.display_bow_of_power(i, self.required_roll, self.range)

            cancel_effect = None if n_attempted_hits == 0 else 'SKIP'

            target_info = self.get_target_info(i)
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=self.required_roll[i],
                                            roll_type=self.roll_type,
                                            cancel_effect=cancel_effect)
            if this_res >= 0:
                result = int(result or this_res)
                n_attempted_hits += 1
            elif n_attempted_hits == 0:
                # attack canceled or no targets, before rolling
                continue
            else:
                # if later rolls are cancelled (-1), that means there was no
                # target in this particular range. Continue the attack.
                continue

        if n_attempted_hits == 0:
            result = -1

        return result
