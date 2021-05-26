from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.misc.TargetingInfo import TargetingInfo


class BowOfPower(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 6
        self.NAME = 'BOW OF POWER'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.already_targeted = []

    def _use(self, die):
        """
        Range 2-4 triple attack on unique targets. If this hero has moved this
        turn, you may add 2 to the die roll.
        :param die:
        :return:
        """
        self.already_targeted = []

        did_mod = False
        if self.hero.moved_this_turn:
            die.modifier += 2
            did_mod = True

        target_info = TargetingInfo(self.hero.position,
                                    [2, 3, 4],
                                    self.target_validity,
                                    linear=False,
                                    los=False,
                                    wrap=True)
        result = 0
        for i in range(3):
            self.ui.display_bow_of_power(self.hero, i)
            cancel_effect = None if i == 0 else 'END'
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=self.required_roll,
                                            roll_type=self.roll_type,
                                            cancel_effect=cancel_effect)
            if this_res >= 0:
                self.already_targeted.append(self.hero.attack.last_hero_targeted)
                result = int(result or this_res)
            elif i == 0:
                # first attack was canceled
                result = -1
                break
            else:
                # if later rolls are cancelled (-1), we need to just return
                # whatever the result of the earlier rolls were
                break

        if did_mod:
            die.modifier -= 2

        return result

    def target_validity(self, entities):
        valid, target = self.hero.attack.target_validity(entities)
        if target is not None and target in self.already_targeted:
            target = None
            valid = False
        return valid, target


# From UI
def display_bow_of_power(self, hero, i):
    if hero.moved_this_turn:
        mod_str = '%s has moved this turn. Die modifier = +2' % hero.NAME
    else:
        mod_str = '%s has NOT moved this turn. Die modifier = 0' % hero.NAME
    print('\nBOW OF POWER (%i/%i): %s' % (i + 1, 3, mod_str))