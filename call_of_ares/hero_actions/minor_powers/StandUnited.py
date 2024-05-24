from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower


class StandUnited(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 2
        self.NAME = 'STAND UNITED'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i\n'
                'Range: 1 (LoS)\n'
                '\n'
                'ATTACK an enemy hero. Then, regardless of the result, select'
                ' an adjacent allied hero and use this die for that  hero\'s'
                ' minor power'
                % (self.hero.NAME, self.NAME, self.required_roll))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [1],
                             self.hero.attack.target_validity,
                             linear=False,
                             los=True,
                             wrap=False)

    def _use(self, die):
        # 1. Attack a hero
        target_info = self.get_target_info()
        result = self.hero.attack.use(die,
                                      target_info=target_info,
                                      required_roll=self.required_roll,
                                      roll_type=self.roll_type,
                                      cancel_effect=None)

        if result == -1:
            # No targets or user cancelled
            return -1

        # 2. Select an ally, use this die to use their minor power
        allied_result = -1
        while allied_result < 0:
            self.ui.display_stand_united()
            cancel_effect = "END"
            adj_allied_hero = self.master.get_hero(self.player,
                                                   self.hero_validity_fn,
                                                   cancel_effect=cancel_effect)

            if adj_allied_hero is None:
                # User cancelled the ally minor power usage, or there was no
                # target
                return result

            allied_result = adj_allied_hero.minor_power.use(die)

        return 0 if (result == 0 and allied_result == 0) else 1

    def hero_validity_fn(self, hero):
        return self.master.board.cube_distance(self.hero.position,
                                               hero.position) == 1
