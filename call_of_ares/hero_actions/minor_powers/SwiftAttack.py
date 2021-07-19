from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower


class SwiftAttack(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'SWIFT ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i\n'
                'Range: 1 (NLR, LoS)\n'
                '\n'
                'Move up to 3 spaces. Once in between moves, you may HIT an'
                ' enemy hero within range.'
                % (self.hero.NAME, self.NAME, self.required_roll))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [1],
                             self.hero.attack.target_validity,
                             linear=True,
                             los=True,
                             wrap=False)

    def _use(self, die):
        """
        Move this hero up to three spaces. You may hit a hero in an adjacent
        space during movement.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type,
                                        self.required_roll,
                                        is_hit=False)
        if result:
            # Move 3, hit one hero on the way

            has_hit = False
            for i in range(3):
                self.ui.display_swift_attack(i, has_hit)
                this_res = self.hero.move.use(max_move=1, cancel_effect='END')
                if this_res == 0:
                    # User cancelled the move. Attack is finished.
                    break
                if not has_hit:
                    self.ui.display_hero_to_hit()
                    target_info = self.get_target_info()
                    self.ui.display_range(target_info, targeting=True)
                    tile, target = self.master.get_target(target_info,
                                                          cancel_effect=None)
                    if target is not None:
                        self.player.hit(target)
                        has_hit = True

        return result
