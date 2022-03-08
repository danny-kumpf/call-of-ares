from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.abstract.Hero import Hero


class SkyShakingThunder(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [3, 4]
        #self.required_roll = 3
        self.NAME = 'SKY-SHAKING THUNDER'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        required = ('%i' % self.required_roll[0] if self.master.settings.n_players == 3
                    else '%i/%i' % (self.required_roll[0], self.required_roll[1]))
        extra_desc = (' Required roll is %i for heroes on the target'
                      ' tile and %i for heroes adjacent to it.'
                      % (self.required_roll[0], self.required_roll[1]))
        extra_desc = '' if self.master.settings.n_players == 3 else extra_desc
        return ('(%s) %s\n'
                ' Roll: %s\n'
                'Range: 0-3 (LR, LoS)\n'
                '\n'
                'Perform a separate ATTACK on every hero within 1 tile of the'
                ' target tile (including allies). AoE also requires LoS.%s'
                % (self.hero.NAME, self.NAME, required, extra_desc))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [0, 1, 2, 3],
                             self.origin_target_validity,
                             linear=True,
                             los=True,
                             wrap=False)

    def _use(self, die):
        """
        Pick a tile up to 3 spaces in a straight line. Use this die to attack
        each figure on or adjacent to the targeted space. Roll each attack
        separately. When attacking a figure on the targeted space, you may add 1
        to your die roll.
        :param die:
        :return:
        """
        origin_target_info = self.get_target_info()
        self.ui.display_range(origin_target_info, targeting=True)
        aoe_target_info = TargetingInfo(
            None,
            [0, 1],
            self.target_validity,
            linear=True,
            los=True,
            wrap=False)
        aoe_targets, origin_tiles = self.master.board.get_aoe_targets(
            origin_target_info, aoe_target_info)
        validated_input = self.ui.prompt_aoe(aoe_targets, origin_tiles)

        if validated_input is None:
            return -1

        targets = aoe_targets[validated_input]
        if len(targets) == 0:
            return -1

        origin_tile = origin_tiles[validated_input]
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

            # Hit for different values depending on range from origin
            dist = self.master.board.cube_distance(origin_tile, tile)
            required = (self.required_roll[1]
                        if dist == 1 and self.master.settings.n_players == 4
                        else self.required_roll[0])

            this_res = self.hero.attack.use(
                die,
                target_hero=target_hero,
                required_roll=required,
                roll_type=self.roll_type)
            result = int(result or this_res)

            first_roll = False

        return result

    def origin_target_validity(self, occupants):
        """
        Where can we fire the bomb? Any square is ok. Always return true.
        :param occupants:
        :return:
        """
        return True, None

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
