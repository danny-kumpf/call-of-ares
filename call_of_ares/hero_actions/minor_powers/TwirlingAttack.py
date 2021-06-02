from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.abstract.Hero import Hero


class TwirlingAttack(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        #self.required_roll = [3, 4]
        self.required_roll = 4
        self.NAME = 'TWIRLING ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i\n'
                'Range: 1-2 (NLR, LOS)\n'
                '\n'
                'Perform a separate ATTACK on every hero within range'
                ' (including allies).'
                % (self.hero.NAME, self.NAME, self.required_roll))

    def _use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [1, 2],
                                    self.target_validity,
                                    linear=False,
                                    los=True,
                                    wrap=True)
        targets = self.master.board.get_valid_targets(target_info)
        if len(targets) == 0:
            return -1

        result = 0
        i = 0
        while len(targets) > 0:
            cancel_effect = None if i == 0 else 'END'
            validated_input = self.ui.prompt_target(targets,
                                                    cancel_effect)
            if validated_input is not None:
                tile, target_hero = targets.pop(validated_input)

                # # Hit for different values depending on range
                # dist = self.master.board.cube_distance(self.hero.position, tile)
                # required = (self.required_roll[0] if dist == 1
                #             else self.required_roll[1])

                this_res = self.hero.attack.use(die,
                                                target_hero=target_hero,
                                                required_roll=self.required_roll,
                                                roll_type=self.roll_type)
                result = int(result or this_res)

            else:
                # User cancelled the action
                if i == 0:
                    # Abort if the first attack was canceled. Otherwise, keep
                    # whatever result we had
                    result = -1
                break

            i += 1

        return result

    def target_validity(self, entities):
        """
        Cant use hero.attack.target_validity, because we want to target allies
        :param entities:
        :return:
        """
        hero = next((item for item in entities
                     if isinstance(item, Hero)), None)
        valid = hero is not None
        return valid, hero
