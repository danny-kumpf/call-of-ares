from call_of_ares.abstract.DiceAction import DiceAction


class MajorPower(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.master)
        self.hero = hero
        self.NAME = None
        self.text = '%s: Use this die for %s' % (self.hero.NAME, self.NAME)
        self.roll_type = 'MAJOR_POWER'

    def _use(self, die):
        pass

    def get_valid_dice(self):
        return {'GREEN', 'PINK'}
