from DiceAction import DiceAction


class Attack(DiceAction):
    def __init__(self, player, hero):
        super().__init__(player)
        self.hero = hero
        self.text = '%s: Use this die to ATTACK' % self.hero.NAME

    def use(self, die):
        resolved = self.hero.attack(die)
        return resolved

    def get_valid_dice(self):
        return {'RED', 'PINK'}
