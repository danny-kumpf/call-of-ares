from call_of_ares.abstract.Token import Token


class EfficientSkillsToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'FAILED_ROLL'
        self.NAME = 'EFFICIENT SKILLS TOKEN'
        self.set_text()

    def _use(self, die):
        n = self.ui.prompt_n_tokens(self)
        if n is not None:
            die.value += n  # Default I guess
            self.consume(n)

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        # Any die is valid
        return None
