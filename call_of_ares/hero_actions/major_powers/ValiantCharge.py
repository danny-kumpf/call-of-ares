from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.abstract.Hero import Hero
from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.misc.PopUpAction import PopUpAction


class ValiantCharge(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [1, 3, 6]
        self.NAME = 'VALIANT CHARGE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.choices = []

    def get_description(self):
        roll_str = ['%i-%i' % (self.required_roll[0], self.required_roll[1]-1),
                    '%i-%i' % (self.required_roll[1], self.required_roll[2]-1),
                    '%i+' % self.required_roll[2]]
        return ('(%s) %s\n'
                ' Roll: %s\n'
                'Range: 0-1 (NLR, LoS)\n'
                '\n'
                'Roll %3s: HIT or COPY\n'
                'Roll %3s: HIT and COPY\n'
                'Roll %3s: HIT twice and COPY\n'
                '\"COPY\": Immediately copy the effect of one artifact owned by'
                ' the target hero\'s player'
                % (self.hero.NAME, self.NAME, ', '.join(roll_str),
                   roll_str[0], roll_str[1], roll_str[2]))

    def set_player(self, player):
        super().set_player(player)
        self.choices = [PopUpAction(self.player, 'HIT'),
                        PopUpAction(self.player, 'COPY')]

    def _use(self, die):
        roll, result = die.perform_roll(self.roll_type)
        if result == 1:
            # Player accepted the roll
            self.ui.display_valiant_charge(roll, self.required_roll)

            if roll < self.required_roll[0]:
                # Fail
                result = 0
            elif roll < self.required_roll[1]:
                # Artifact OR hit
                validated_input = self.ui.prompt_from_list(
                    self.choices,
                    'Choices for %s' % self.NAME,
                    'Select a choice',
                    cancel_effect='FORCE'
                )
                if validated_input is None:
                    result = 0
                    return result

                target_info = self.get_target_info(validated_input)
                tile, target = self.master.get_target(target_info,
                                                      cancel_effect='FAIL')
                if target is None:
                    # User cancelled this action, or there were no targets
                    result = 0
                    return result

                if validated_input == 0:
                    # Single hit
                    self.player.hit(target)
                elif validated_input == 1:
                    # Copy one of their artifacts' effects
                    self.steal_artifact_effect(target.player,
                                               cancel_effect='FORCE')
            else:
                # Roll is 4 or greater, so we're doing a multiple action
                if roll < self.required_roll[2]:
                    need_to_target = ['ARTIFACT', 'HERO']
                else:
                    need_to_target = ['ARTIFACT', 'HERO', 'HERO']

                result = 0
                n = len(need_to_target)
                for i in range(len(need_to_target)):
                    self.ui.display_valiant_charge(roll, self.required_roll, i, n)
                    if 'ARTIFACT' in need_to_target and 'HERO' in need_to_target:
                        validated_input = self.ui.prompt_from_list(
                            self.choices,
                            'Choices for %s' % self.NAME,
                            'Select a choice',
                            cancel_effect='END'
                        )
                    elif 'HERO' in need_to_target:
                        validated_input = 0
                    else:
                        validated_input = 1

                    if validated_input is None:
                        # User cancelled. Return whatever's happened so far.
                        result = 0 if i == 0 else result
                        return result

                    target_info = self.get_target_info(validated_input)
                    tile, target = self.master.get_target(
                        target_info, cancel_effect='END')

                    if target is None:
                        # User cancelled this action or there were no targets
                        result = 0 if i == 0 else result
                        return result
                    else:
                        if validated_input == 0:
                            need_to_target.remove('HERO')
                            self.player.hit(target)
                        elif validated_input == 1:
                            need_to_target.remove('ARTIFACT')
                            self.steal_artifact_effect(target.player,
                                                       cancel_effect='FORCE')
        return result

    def steal_artifact_effect(self, player, cancel_effect=None):
        artifacts = player.artifacts + player.used_artifacts
        validated_input = self.ui.prompt_from_list(
            artifacts,
            'Player %s\'s Artifacts:' % player.NAME,
            'Choose an artifact to COPY',
            cancel_effect=cancel_effect
        )
        if validated_input is None:  # turn timeout
            validated_input = 0

        to_use = artifacts[validated_input].__class__(self.master)
        to_use.set_player(self.player)
        to_use.use()
        del to_use

    def artifact_owner_validity(self, entities):
        """
        What targets can we select for steal_artifact_effect? Any hero, even
        our own.
        :param entities:
        :return:
        """
        hero = next((item for item in entities
                     if isinstance(item, Hero)), None)
        valid = hero is not None
        return valid, hero

    def get_target_info(self, validated_input):
        """

        :param validated_input: (int)
            0: We're hitting a hero
            1: We're COPYing an artifact
        :return:
            TargetingInfo object
        """
        if validated_input == 0:
            target_info = TargetingInfo(
                self.hero.position,
                [1],
                self.hero.attack.target_validity,
                linear=False,
                los=True,
                wrap=False)
        else:
            target_info = TargetingInfo(
                self.hero.position,
                [0, 1],
                self.artifact_owner_validity,
                linear=False,
                los=True,
                wrap=False)
        return target_info