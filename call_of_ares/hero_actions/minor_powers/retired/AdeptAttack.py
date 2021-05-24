from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower


class AdeptAttack(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 4
        self.NAME = 'ADEPT ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.SPEND_FOR = 2

    def _use(self, die):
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

        if result == -1:
            # No targets or user cancelled
            validated_input = self.ui.prompt_fail_adept_attack()
            if validated_input == 0:
                result = 0

        if result >= 0:
            # Always spend for fail value
            die.spend_for = self.SPEND_FOR

            # Draw a die if the attack fails
            if result == 0:
                drawn = self.player.draw_dice(1)
                drawn[0].set_is_drawn(True)

        return result
