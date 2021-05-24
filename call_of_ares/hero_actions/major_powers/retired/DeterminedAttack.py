from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MajorPower import MajorPower


class DeterminedAttack(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [3, 6]
        self.NAME = 'DETERMINED ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def _use(self, die):

        # You may use any blessing to move the TEMPLAR one space
        while len(self.player.blessings) > 0:
            # flip over a blessing to move
            self.ui.display_determined_attack()
            validated_input = self.ui.prompt_from_list(
                self.player.blessings,
                'Your Unused Blessings (for %s):' % self.NAME,
                '(%s): Use a Blessing to MOVE (any other input to CONTINUE)' % (self.NAME),
                cancel_effect='CONTINUE'
            )
            if validated_input is not None:
                self.player.blessings[validated_input].consume()
                self.hero.move.use(max_move=1)
            else:
                break

        # Do the double hit
        target_info = TargetingInfo(self.hero.position,
                                    [1],
                                    self.hero.attack.target_validity,
                                    linear=True,
                                    los=True,
                                    wrap=False)
        result = 0
        for i in range(len(self.required_roll)):

            # Second hits on one less per blessing
            required = self.required_roll[i]
            if i == 1:
                required -= (len(self.player.blessings)
                             + len(self.player.used_blessings))

            cancel_effect = None if i == 0 else 'END'
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=required,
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
