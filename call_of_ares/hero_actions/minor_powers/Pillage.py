from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.tokens.CycleDieToken import CycleDieToken
from call_of_ares.tokens.MovementToken import MovementToken
from call_of_ares.tokens.RerollToken import RerollToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken


class Pillage(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [3, 3]
        self.NAME = 'PILLAGE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                'Roll: %i/%i\n'
                '\n'
                'Twice, use this die to SEARCH ARTIFACT.'
                % (self.hero.NAME, self.NAME,
                   self.required_roll[0], self.required_roll[1]))

    def _use(self, die):
        result = 0
        for i in range(len(self.required_roll)):
            self.ui.display_pillage(i, len(self.required_roll))

            cancel_effect = None if i == 0 else 'END'
            this_res = self.hero.search_artifact.use(
                die,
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

    def get_target_info(self):
        return self.hero.search_artifact.get_target_info()
