from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.abstract.Hero import Hero
from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.TargetingInfo import TargetingInfo


class ValiantCharge(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [2, 4, 6]
        self.NAME = 'VALIANT CHARGE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        roll, result = die.perform_roll(self.roll_type)
        if result == 1:
            # Player accepted the roll
            self.ui.display_valiant_charge(roll, self.required_roll)
            either_target = TargetingInfo(
                self.hero.position,
                [0, 1],
                self.artifact_or_hero,
                linear=False,
                los=True,
                wrap=False)
            artifact_only = TargetingInfo(
                self.hero.position,
                [0, 1],
                self.hero.search_artifact.target_validity,
                linear=False,
                los=True,
                wrap=False)
            hero_only = TargetingInfo(
                self.hero.position,
                [1],
                self.hero.attack.target_validity,
                linear=False,
                los=True,
                wrap=False)

            if roll < self.required_roll[0]:
                # Fail
                result = 0
            elif roll < self.required_roll[1]:
                # Artifact OR hit
                tile, target = self.master.get_target(either_target,
                                                      cancel_effect='FAIL')
                if target is None:
                    # User cancelled this action, or there were no targets
                    result = 0
                else:
                    if isinstance(target, Artifact):
                        self.player.add_artifact(target)
                    elif isinstance(target, Hero):
                        self.player.hit(target)
            else:
                # Roll is 4 or greater, so we're doing a double action
                if roll < self.required_roll[2]:
                    need_to_target = ['ARTIFACT', 'HERO']
                else:
                    need_to_target = ['ARTIFACT', 'HERO', 'HERO']

                for i in range(len(need_to_target)):
                    if 'ARTIFACT' in need_to_target and 'HERO' in need_to_target:
                        tile, target = self.master.get_target(
                            either_target, cancel_effect='END')
                    elif 'ARTIFACT' in need_to_target:
                        tile, target = self.master.get_target(
                            artifact_only, cancel_effect='END')
                    else:
                        tile, target = self.master.get_target(
                            hero_only, cancel_effect='END')

                    if target is None:
                        # User cancelled this action or there were no targets
                        if i == 0:
                            result = 0
                            break
                    else:
                        if isinstance(target, Artifact):
                            need_to_target.remove('ARTIFACT')
                            self.player.add_artifact(target)
                        elif isinstance(target, Hero):
                            need_to_target.remove('HERO')
                            self.player.hit(target)

        return result

    def artifact_or_hero(self, entities):
        unused1, artifact = self.hero.search_artifact.target_validity(entities)
        unused2, hero = self.hero.attack.target_validity(entities)

        # artifact = next((item for item in entities
        #                  if isinstance(item, Artifact)), None)
        # hero = next((item for item in entities
        #              if (isinstance(item, Hero) and item is not self.hero)), None)
        targets = [item for item in [artifact, hero] if item is not None]
        valid = len(targets) > 0

        return valid, targets
