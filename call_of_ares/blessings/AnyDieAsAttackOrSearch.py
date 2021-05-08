from call_of_ares.abstract.Blessing import Blessing


class AnyDieAsAttackOrSearch(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Blessing: Use any die to ATTACK or SEARCH'
        self.valid_dice = {'WHITE', 'BLUE', 'RED', 'YELLOW', 'GREEN', 'PINK'}
        self.link_graphic('blessing_any_die_atk_search.png')

    def use(self):
        die = self.master.get_die(self.player,
                                  self.dice_validity,
                                  cancel_effect=None)
        if die is not None:
            result = die.use(
                roll_types={'ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN'})
            if result >= 0:
                self.consume()

    def dice_validity(self, die):
        return die in self.player.ready_pool and die.NAME in self.valid_dice
