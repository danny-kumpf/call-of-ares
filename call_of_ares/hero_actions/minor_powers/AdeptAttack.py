from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower
import types


class AdeptAttack(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 4
        self.NAME = 'ADEPT ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [1],
                                    self.hero.attack.target_validity,
                                    linear=True,
                                    los=True,
                                    wrap=False)

        # Attack a hero
        result = self.hero.attack.use(die,
                                      target_info=target_info,
                                      required_roll=self.required_roll,
                                      roll_type=self.roll_type,
                                      cancel_effect=None,
                                      allow_fail=True)
        if result >= 0:
            # Always spend for fail value
            #die.temp_consume = types.MethodType(temp_consume, die)
            die.consume_for = 0

            # Draw a die if the attack fails
            if result == 0:
                self.player.draw_dice(1)

        return result


def temp_consume(self, result):
    """
    Create a temporary consume method that forces dice to be spent for their
    fail value, regardless of result
    :param die:
    :return:
    """
    self._consume(0)

