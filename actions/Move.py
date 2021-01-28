from DiceAction import DiceAction


class Move(DiceAction):
    def __init__(self, player, hero):
        super().__init__(player)
        self.hero = hero
        self.text = '%s: Use this die to MOVE' % self.hero.NAME
        self.wild_move = {'BLUE', 'RED', 'YELLOW', 'GREEN'}

    def use(self, die):
        resolved = self.hero.move(die)
        if resolved and die.NAME in self.wild_move:
            self.player.used_wild_move = True
        return resolved

    def get_valid_dice(self):
        valid = {'WHITE', 'PINK'}
        if not self.player.used_wild_move:
            valid.update(self.wild_move)
        return valid
