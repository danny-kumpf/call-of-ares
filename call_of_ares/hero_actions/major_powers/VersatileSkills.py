from call_of_ares.abstract.MajorPower import MajorPower


class VersatileSkills(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = None
        self.NAME = 'VERSATILE SKILLS'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                '\n'
                'Twice, use the MINOR POWER of any Hero drafted this game.'
                ' Subtract 1 from all die rolls. You may not use the same power'
                ' more than once per turn (even across separate uses of this'
                ' ability).'
                % (self.hero.NAME, self.NAME))

    def _use(self, die):
        die.modifier -= 1  # Subtract one from the die roll

        result = 0
        completed_mp = 0
        while completed_mp < 2:
            self.ui.display_versatile_skills(completed_mp)
            cancel_effect = None if completed_mp == 0 else 'END'
            minor_power = self.master.get_action(None, None,
                                                 cancel_effect=cancel_effect,
                                                 actions=self.hero.all_minor_powers)

            if minor_power is not None:
                power_copy = minor_power.__class__(self.hero)
                power_copy.set_player(self.player)
                power_copy.roll_type = 'MAJOR_POWER'
                this_res = power_copy.use(die)
                if this_res >= 0:
                    # Minor power was used and either failed or succeeded
                    completed_mp += 1
                    result = int(result or this_res)
                    self.hero.all_minor_powers.remove(minor_power)
                else:
                    # User cancelled after selecting a minor power
                    continue
            else:
                # User failed to select a minor power
                if completed_mp == 0:
                    result = -1
                    break
                else:
                    # if the second mP is cancelled outright, we need to just
                    # return whatever the result of the first roll was. No-op.
                    break

        die.modifier += 1  # reset the die's modifier
        return result
