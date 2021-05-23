from call_of_ares.abstract.Artifact import Artifact


class YellowGreenWild(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Artifact: Use a YELLOW or GREEN die for any action'
        self.valid_dice = {'YELLOW', 'GREEN'}

    def _use(self):
        die = self.master.get_die(self.player,
                                  self.dice_validity,
                                  cancel_effect=None)
        result = -1
        if die is not None:
            result = die.use(roll_types={
                'MOVE', 'SEARCH_CROWN', 'SEARCH_ARTIFACT', 'ATTACK',
                'SEARCH_ALTAR', 'MINOR_POWER', 'MAJOR_POWER'
            })
            if result >= 0:
                self.consume()
        return result

    def dice_validity(self, die):
        return (die in self.player.ready_pool
                and die.NAME in self.valid_dice
                and not die.is_being_used)

