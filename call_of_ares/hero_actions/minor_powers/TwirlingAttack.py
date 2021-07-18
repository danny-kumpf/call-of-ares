from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.abstract.Hero import Hero


class TwirlingAttack(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [4, 5]
        self.NAME = 'TWIRLING ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        required = ('%i' % self.required_roll[0] if self.master.N_PLAYERS == 3
                    else '%i/%i' % (self.required_roll[0], self.required_roll[1]))
        extra_desc = ('Required roll is %i for adjacent heroes and %i'
                      ' for non-adjacent heroes.' % (self.required_roll[0],
                                                     self.required_roll[1]))
        extra_desc = '' if self.master.N_PLAYERS == 3 else extra_desc
        return ('(%s) %s\n'
                ' Roll: %s\n'
                'Range: 1-2 (NLR, LOS)\n'
                '\n'
                'Perform a separate ATTACK on every hero within range'
                ' (including allies). %s'
                % (self.hero.NAME, self.NAME, required, extra_desc))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [1, 2],
                             self.target_validity,
                             linear=False,
                             los=True,
                             wrap=True)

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
        first_roll = True
        while len(targets) > 0:
            cancel_effect = None if first_roll else 'FORCE'
            validated_input = self.ui.prompt_target(targets,
                                                    cancel_effect)
            if validated_input is None:
                if first_roll:
                    # Abort if the first attack was canceled.
                    return -1
                else:  # turn timeout
                    validated_input = 0

            tile, target_hero = targets.pop(validated_input)

            # Hit for different values depending on range
            dist = self.master.board.cube_distance(self.hero.position, tile)
            required = (self.required_roll[1]
                        if dist == 2 and self.master.N_PLAYERS == 4
                        else self.required_roll[0])

            this_res = self.hero.attack.use(die,
                                            target_hero=target_hero,
                                            required_roll=required,
                                            roll_type=self.roll_type)
            result = int(result or this_res)

            first_roll = False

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
