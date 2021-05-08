from call_of_ares.abstract.Blessing import Blessing


class ModifyRedOrBlue(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Re-roll or add one to a RED or BLUE die'
        self.choices = {
            0: 'Re-Roll',
            1: 'Add one'
        }
        self.link_graphic('blessing_modify_red_or_blue.png')

    def use(self, die):
        choice = self.ui.prompt_consumable_choice(self.choices)
        if choice is not None:
            if choice == 0:
                die.roll()
            else:
                die.value += 1  # Default I guess
            self.consume()

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        return {'RED', 'BLUE'}
