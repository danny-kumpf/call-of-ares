from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
from call_of_ares.misc.PopUpAction import PopUpAction


class AdeptAttack(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 4
        self.NAME = 'ADEPT ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.N_DRP1 = 2
        self.choices = []

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i\n'
                'Range: 1 (NLR, LoS)\n'
                '\n'
                'ATTACK an enemy hero within range. Then, gain 2 DIE ROLL PLUS'
                ' ONE Tokens. You may use this ability when there are no heroes'
                ' within range.'
                % (self.hero.NAME, self.NAME, self.required_roll))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [1],
                             self.hero.attack.target_validity,
                             linear=False,
                             los=True,
                             wrap=False)

    def set_player(self, player):
        super().set_player(player)
        self.choices = [PopUpAction(self.player, 'FAIL'),
                        PopUpAction(self.player, 'KEEP')]

    def _use(self, die):
        # Attack a hero
        target_info = self.get_target_info()
        self.ui.display_range(target_info, targeting=True)
        result = self.hero.attack.use(die,
                                      target_info=target_info,
                                      required_roll=self.required_roll,
                                      roll_type=self.roll_type,
                                      cancel_effect=None)

        if result == -1:
            # No targets or user cancelled
            validated_input = self.ui.prompt_fail_adept_attack(self.choices)
            if validated_input == 0:
                result = 0

        if result >= 0:
            self.player.add_token(DieRollPlusOneToken, self.N_DRP1)

        return result
