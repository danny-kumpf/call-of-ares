from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower
from call_of_ares.abstract.Hero import Hero


class MightyJavelin(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'MIGHTY JAVELIN'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def _use(self, die):
        target_info = TargetingInfo(self.hero.position,
                                    [1, 2, 3, 4],
                                    self.target_validity,
                                    linear=True,
                                    los=True,
                                    wrap=False)
        directional_targets, directions = self.master.board.get_targets_per_direction(
            target_info)
        validated_input = self.ui.prompt_aoe(directional_targets, directions)
        if validated_input is None:
            result = -1
        else:
            targets = directional_targets[validated_input]
            if len(targets) == 0:
                return -1

            result = 0
            first_roll = True
            while len(targets) > 0:
                cancel_effect = None if first_roll else 'END'
                validated_input = self.ui.prompt_target(targets,
                                                        cancel_effect)
                if validated_input is not None:
                    tile, target_hero = targets.pop(validated_input)

                    this_res = self.hero.attack.use(
                        die,
                        target_hero=target_hero,
                        required_roll=self.required_roll,
                        roll_type=self.roll_type
                    )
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

