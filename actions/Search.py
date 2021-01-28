from DiceAction import DiceAction


class Search(DiceAction):
    def __init__(self, player, hero):
        super().__init__(player)
        self.hero = hero
        self.text = '%s: Use this die to SEARCH' % self.hero.NAME

    def use(self, die):
        resolved = self.hero.search(die)
        return resolved

    def get_valid_dice(self):
        return {'BLUE', 'PINK'}
