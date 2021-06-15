from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.abstract.Hero import Hero


class SkyShakingThunder(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        #self.required_roll = [3, 4]
        self.required_roll = 3
        self.NAME = 'SKY-SHAKING THUNDER'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i\n'
                'Range: 0-3 (LR, LoS)\n'
                '\n'
                'Perform a separate ATTACK on every hero within 1 tile of the'
                ' target tile (including allies). AoE also requires LoS.'
                % (self.hero.NAME, self.NAME, self.required_roll))

    def _use(self, die):
        """
        Pick a tile up to 3 spaces in a straight line. Use this die to attack
        each figure on or adjacent to the targeted space. Roll each attack
        separately. When attacking a figure on the targeted space, you may add 1
        to your die roll.
        :param die:
        :return:
        """
        origin_target_info = TargetingInfo(
            self.hero.position,
            [0, 1, 2, 3],
            self.origin_target_validity,
            linear=True,
            los=True,
            wrap=False)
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

        # origin_tile = origin_tiles[validated_input]
        result = 0
        first_roll = True
        while len(targets) > 0:
            cancel_effect = None if first_roll else 'END'
            validated_input = self.ui.prompt_target(targets,
                                                    cancel_effect)
            if validated_input is not None:
                tile, target_hero = targets.pop(validated_input)

                # # Hit for different values depending on range from origin
                # dist = self.master.board.cube_distance(origin_tile,
                #                                        tile)
                # required = (self.required_roll[0] if dist == 0
                #             else self.required_roll[1])

                this_res = self.hero.attack.use(
                    die,
                    target_hero=target_hero,
                    required_roll=self.required_roll,
                    roll_type=self.roll_type)
                result = int(result or this_res)

            else:
                # User cancelled the action
                if first_roll:
                    # Abort if the first attack was canceled. Otherwise,
                    # keep whatever result we had
                    result = -1
                break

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
