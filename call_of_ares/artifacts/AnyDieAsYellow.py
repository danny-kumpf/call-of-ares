from call_of_ares.abstract.Artifact import Artifact


class AnyDieAsYellow(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Artifact: Use any die for a MINOR_POWER or ALTAR roll'
        self.valid_dice = {'WHITE', 'RED', 'BLUE', 'YELLOW', 'GREEN', 'PINK'}

    def use(self):
        die = self.master.get_die(self.player,
                                  self.dice_validity,
                                  cancel_effect=None)
        result = -1
        if die is not None:
            result = die.use(roll_types={'SEARCH_ALTAR', 'MINOR_POWER'})
            if result >= 0:
                self.consume()
        return result

    def dice_validity(self, die):
        return (die in self.player.ready_pool
                and die.NAME in self.valid_dice
                and not die.is_being_used)

