from call_of_ares.abstract.Blessing import Blessing


class ModifySearchOrAttack(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'FAILED_ROLL'
        self.text = 'Blessing: Re-roll or add one to a SEARCH or ATTACK roll'
        self.choices = {
            0: 'Re-Roll',
            1: 'Add one'
        }
        self.link_graphic('blessing_modify_atk_or_search.png')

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
        return {'ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN'}

    def get_valid_dice(self):
        # Any die is valid
        return None
