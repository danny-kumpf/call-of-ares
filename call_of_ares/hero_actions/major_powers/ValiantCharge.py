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
                'Roll %3s: Once, HIT or COPY\n'
                'Roll %3s: Twice, HIT or COPY\n'
                'Roll %3s: Three times, HIT or COPY\n'
                '\"COPY\": Immediately copy the effect of one artifact owned by'
                ' the target hero\'s player. The %s may target himself.'
                % (self.hero.NAME, self.NAME, ', '.join(roll_str),
                   roll_str[0], roll_str[1], roll_str[2], self.hero.NAME))

    def set_player(self, player):
        super().set_player(player)
        self.choices = [PopUpAction(self.player, 'HIT'),
                        PopUpAction(self.player, 'COPY')]

    def _use(self, die):
        roll, result = die.perform_roll(self.roll_type)

        if result == 1:
            # Player accepted the roll
            self.ui.display_valiant_charge(roll, self.required_roll)

            n_actions = next((idx for idx in range(len(self.required_roll))
                             if roll < self.required_roll[idx]), 3)
            used_actions = 0
            while used_actions < n_actions:
                self.ui.display_valiant_charge(roll,
                                               self.required_roll,
                                               used_actions,
                                               n_actions)
                validated_input = self.ui.prompt_from_list(
                    self.choices,
                    'Choices for %s' % self.NAME,
                    'Select a choice',
                    cancel_effect='END'
                )

                if validated_input is None:
                    # User cancelled. Return whatever's happened so far.
                    result = 0 if used_actions == 0 else result
                    break

                target_info = self.get_target_info(validated_input)
                self.ui.display_range(target_info, targeting=True)
                tile, target = self.master.get_target(
                    target_info, cancel_effect=None)

                if target is None:
                    # Hit Back after selecting HIT or COPY
                    continue
                else:
                    # This move needs its own separate increment
                    self.master.timer.add_increment()

                    if validated_input == 0:  # hit
                        self.player.hit(target)
                        used_actions += 1
                        result = 1
                    elif validated_input == 1:  # copy
                        used_afct = self.steal_artifact_effect(target.player)
                        if used_afct:
                            used_actions += 1
                            result = 1
                        else:
                            continue

        return result

    def steal_artifact_effect(self, player):
        artifacts = player.artifacts + player.used_artifacts
        validated_input = self.ui.prompt_from_list(
            artifacts,
            'Player %s\'s Artifacts:' % player.NAME,
            'Choose an artifact to COPY',
            cancel_effect=None
        )
        if validated_input is None:  # turn timeout
            return False
        else:
            # Create a new instance of that artifact and use it
            to_use = artifacts[validated_input].__class__(self.master)
            to_use.set_player(self.player)
            to_use.use()


            return True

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

    def get_target_info(self, validated_input=0):
        """

        :param validated_input: (int)
            0: We're hitting a hero
            1: We're COPYing an artifact
        :return:
            TargetingInfo object
        """
        if validated_input >= 2:
            raise IndexError('Expected input i < 2')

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