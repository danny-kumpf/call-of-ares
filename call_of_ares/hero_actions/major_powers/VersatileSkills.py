from call_of_ares.abstract.MajorPower import MajorPower


class VersatileSkills(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.NAME = 'VERSATILE SKILLS'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def use(self, die):
        if len(self.hero.all_minor_powers) == 0:
            self.hero.compile_minor_powers()

        minor_power = self.master.get_action(None, None, None,
                                             actions=self.hero.all_minor_powers)

        die.modifier += 1  # Add one to the die roll
        if minor_power is not None:
            result = minor_power.use(die)
        else:
            result = -1
        die.modifier -= 1  # reset the die's modifier

        return result
