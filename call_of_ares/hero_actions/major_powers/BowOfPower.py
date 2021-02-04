from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.misc.TargetingInfo import TargetingInfo


class BowOfPower(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.hero = hero
        self.NAME = 'BOW OF POWER'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        """
        Range 4 attack. If this hero has not moved, you may attack a second
        time. If you do, this hero may not move this turn.
        :param die:
        :return:
        """
        self.ui.display_bow_of_power(self.hero)
        target_info = TargetingInfo(self.hero.position,
                                    [1, 2, 3, 4],
                                    self.hero.attack.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=False)

        # First attack (we can always do this)
        result = self.hero.attack.use(die,
                                      target_info=target_info,
                                      required_roll=self.required_roll,
                                      roll_type='MAJOR_POWER',
                                      cancel_effect=None)
        if result == -1:
            # User cancelled first attack. Exit.
            return result

        # Second attack (only if Assyrian has not moved)
        if not self.hero.moved_this_turn:
            result2 = self.hero.attack.use(die,
                                           target_info=target_info,
                                           required_roll=self.required_roll,
                                           roll_type='MAJOR_POWER',
                                           cancel_effect='END')
            if result2 >= 0:
                # User did not cancel the attack
                result = int(result2 or result)
                self.hero.move.is_restricted = True
            else:
                # if the second roll is cancelled (-1), we need to just return
                # whatever the result of the first roll was. So, no-op.
                pass

        return result
