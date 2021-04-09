from call_of_ares.abstract.MinorPower import MinorPower


class AdeptAttack(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 2
        self.NAME = 'ADEPT ATTACK'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        """
        Re-use an artifact you've used this game
        :param die:
        :return:
        """
        if len(self.player.used_artifacts) == 0:
            self.ui.display_no_targets()
            return -1

        roll, result = die.perform_roll(self.roll_type, self.required_roll)
        if result:
            artifact_result = -1
            while artifact_result < 0:
                self.ui.display_adept_attack()
                validated_input = self.ui.prompt_from_list(
                    self.player.used_artifacts,
                    'Artifacts you\'ve used:',
                    'Select an artifact to re-use',
                    cancel_effect='FORCE'
                )
                if validated_input is None:  # timeout
                    artifact_to_use = self.player.used_artifacts[0]
                else:
                    artifact_to_use = self.player.used_artifacts[validated_input]
                artifact_result = artifact_to_use.use()

        return result
