from call_of_ares.abstract.Token import Token


class DieRollPlusOneToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'FAILED_ROLL'
        self.NAME = 'DIE ROLL PLUS ONE TOKEN'
        self.set_text()
        self.link_graphic()

    def get_description(self):
        return ('%s\n'
                '\n'
                'Add 1 to any die roll.'
                % (self.NAME))

    def _use(self, die):
        n = 1  # self.ui.prompt_n_tokens(self)
        if n is not None:
            die.set_value(die.value + n)
            self.consume(n)

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die is valid
        return None
