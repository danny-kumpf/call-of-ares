from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.misc.TargetingInfo import TargetingInfo


class BowOfPower(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [4, 3]
        self.NAME = 'BOW OF POWER'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i/%i\n'
                'Range: 2-4 (WRAP)\n'
                '\n'
                'Twice, perform an ATTACK. On the first roll, before choosing'
                ' a target, move the %s up to the number of tiles shown on the'
                ' die.'
                % (self.hero.NAME, self.NAME, self.required_roll[0],
                   self.required_roll[1], self.hero.NAME))

    def _use(self, die):
        """
        Range 2-4 double attack. After the first roll, you may move the Assyrian
        up to the number of tiles shown on the die.
        :param die:
        :return:
        """
        # First, roll the die and move
        self.ui.display_bow_of_power(0)
        roll, result = die.perform_roll(self.roll_type,
                                        allow_fail=True,
                                        allow_mods=True)
        if result < 1:
            # Player failed the die
            return result

        # Move up to the amount rolled
        result = self.hero.move.use(max_move=min(roll, 6),
                                    cancel_effect='CONT')

        # Have to set this AFTER moving
        target_info = TargetingInfo(self.hero.position,
                                    [2, 3, 4],
                                    self.hero.attack.target_validity,
                                    linear=False,
                                    los=False,
                                    wrap=True)

        # Perform the first hit if we rolled high enough
        if roll >= self.required_roll[0]:
            self.ui.display_bow_of_power(1)
            tile, target = self.master.get_target(target_info,
                                                  cancel_effect='END')
            if target is not None:
                self.player.hit(target)
            else:
                # Player cancelled during first hit, we're done
                return result

        # Now do a normal attack roll
        self.ui.display_bow_of_power(2)
        this_res = self.hero.attack.use(die,
                                        target_info=target_info,
                                        required_roll=self.required_roll[1],
                                        roll_type=self.roll_type,
                                        cancel_effect='END')
        if this_res >= 0:
            result = int(result or this_res)
        else:
            # player cancelled. keep old ressult. no-op.
            pass

        return result


# From UserInterface
def display_bow_of_power(self, i):
    if i == 0:
        self.latest_info = 'BOW OF POWER: MOVE'
        print('\nBOW OF POWER: Move up to the number shown on the die')
    else:
        self.latest_info = 'BOW OF POWER: ATTACK (%i/%i)' % (i, 2)
        print('\nBOW OF POWER: Ranged attack (%i/%i)' % (i, 2))
