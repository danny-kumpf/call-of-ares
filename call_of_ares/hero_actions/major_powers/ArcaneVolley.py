from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MajorPower import MajorPower


class ArcaneVolley(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 6
        self.NAME = 'ARCANE VOLLEY'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.MAX_HITS = 10
        self.STARTING_HITS = 3

    def get_description(self):
        n_afct = (0 if self.player is None
                  else (len(self.player.artifacts)
                        + len(self.player.used_artifacts)))
        return ('(%s) %s\n'
                '     Roll: %i\n'
                '    Range: 3-4 (WRAP)\n'
                'ARTIFACTS: %i (+%i hits)\n'
                '\n'
                'Perform %i ATTACKS, plus an additional ATTACK for every two'
                ' ARTIFACTS you own (rounded down).'
                % (self.hero.NAME, self.NAME, self.required_roll, n_afct,
                   n_afct//2, self.STARTING_HITS))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [3, 4],
                             self.hero.attack.target_validity,
                             linear=False,
                             los=False,
                             wrap=True)

    def _use(self, die):
        n_afct = len(self.player.artifacts) + len(self.player.used_artifacts)
        n_hits = self.STARTING_HITS + n_afct//2
        result = 0 if n_hits > 0 else -1
        for i in range(n_hits):
            self.ui.display_arcane_volley(i, n_hits)
            cancel_effect = None if i == 0 else 'END'

            target_info = self.get_target_info()
            self.ui.display_range(target_info, targeting=True)
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=self.required_roll,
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
                # whatever the result of the earlier rolls were
                break

        return result
