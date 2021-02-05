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
        roll, result = die.perform_roll('MAJOR_POWER')
        if result == 1:
            # Player accepted the roll
            self.ui.display_valiant_charge(roll, self.required_roll)
            either_target = TargetingInfo(self.hero.position,
                                          [0, 1],
                                          self.artifact_or_hero,
                                          linear=False,
                                          los=True,
                                          wrap=False)
            artifact_only = TargetingInfo(self.hero.position,
                                          [0, 1],
                                          self.just_artifact,
                                          linear=False,
                                          los=True,
                                          wrap=False)
            hero_only = TargetingInfo(self.hero.position,
                                      [1],
                                      self.just_hero,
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
                        self.master.board.remove(tile, target)
                    elif isinstance(target, Hero):
                        self.player.hit(target)
            else:
                # Roll is 4 or greater, so we're doing a double action
                targeted_already = None
                for i in range(2):
                    if roll < self.required_roll[2]:
                        # Artifact AND hit, but not two of the same
                        if targeted_already is None:
                            tile, target = self.master.get_target(
                                either_target, cancel_effect='END')
                        elif targeted_already == 'ARTIFACT':
                            tile, target = self.master.get_target(
                                hero_only, cancel_effect='END')
                        else:
                            tile, target = self.master.get_target(
                                artifact_only, cancel_effect='END')

                    else:
                        # Both can be hits or artifacts
                        tile, target = self.master.get_target(
                            either_target, cancel_effect='FAIL')

                    if target is None:
                        # User cancelled this action or there were no targets
                        if i == 0:
                            result = 0
                            break
                    else:
                        if isinstance(target, Artifact):
                            targeted_already = 'ARTIFACT'
                            self.player.add_artifact(target)
                            self.master.board.remove(tile, target)
                        elif isinstance(target, Hero):
                            targeted_already = 'HERO'
                            self.player.hit(target)

        return result

    def artifact_or_hero(self, entities):
        artifact = next((item for item in entities
                         if isinstance(item, Artifact)), None)
        hero = next((item for item in entities
                     if (isinstance(item, Hero) and item is not self.hero)), None)
        targets = [item for item in [artifact, hero] if item is not None]
        valid = len(targets) > 0
        return valid, targets

    def just_hero(self, entities):
        return self.hero.attack.target_validity(entities)

    def just_artifact(self, entities):
        return self.hero.search_artifact.target_validity(entities)
