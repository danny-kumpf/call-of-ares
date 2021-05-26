from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MajorPower import MajorPower


class ArcaneVolley(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 6
        self.NAME = 'ARCANE VOLLEY'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.MAX_HITS = 10

    def _use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [3, 4],
                                    self.hero.attack.target_validity,
                                    linear=False,
                                    los=False,
                                    wrap=True)

        n_hits = min(self.MAX_HITS, (len(self.player.artifacts)
                                     + len(self.player.used_artifacts)))
        result = 0 if n_hits > 0 else -1
        for i in range(n_hits):
            self.ui.display_arcane_volley(i, n_hits)
            cancel_effect = None if i == 0 else 'END'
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
