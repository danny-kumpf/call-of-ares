from call_of_ares.abstract.Blessing import Blessing


class ModifyMajorPowerRoll(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Re-roll or add 1 to a MAJOR POWER roll'
        self.choices = {
            0: 'Re-Roll',
            1: 'Add one'
        }
        self.link_graphic('blessing_mod_major_power.png')

    def use(self, die):
        choice = self.ui.prompt_consumable_choice(self.choices)
        if choice is not None:
            if choice == 0:
                die.roll()
            else:
                die.value += 1  # Default I guess
            self.consume()

    def get_valid_roll_types(self):
        return {'MAJOR_POWER'}

    def get_valid_dice(self):
        # Any die is valid
        return None
