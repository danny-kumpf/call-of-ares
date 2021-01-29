from DiceAction import DiceAction


class MajorPower(DiceAction):
    def __init__(self, player, hero):
        super().__init__(player)
        self.hero = hero
        self.text = '%s: Use this die for MAJOR POWER' % self.hero.NAME

    def use(self, die):
        resolved = self.hero.MAJOR_POWER.use(die)
        return resolved

    def get_valid_dice(self):
        return {'GREEN', 'PINK'}
