from call_of_ares.abstract.Altar import Altar
import os


class WildDieAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = 'Major Altar: Use any die for any action'
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3
        self.valid_dice = {'WHITE', 'BLUE', 'RED', 'YELLOW', 'GREEN', 'PINK'}

        # Create and link the graphic
        self.sprite_path = os.path.join(
            'graphics', 'board_objects', 'major_altar.png')
        self.link_graphic()

    def use(self):
        die = self.master.get_die(self.player,
                                  self.dice_validity,
                                  cancel_effect=None)
        if die is not None:
            result = die.use(roll_types={
                'MOVE', 'SEARCH_CROWN', 'SEARCH_ARTIFACT', 'ATTACK',
                'SEARCH_ALTAR', 'MINOR_POWER', 'MAJOR_POWER'
            })
            if result >= 0:
                self.consume()

    def dice_validity(self, die):
        return die in self.player.ready_pool and die.NAME in self.valid_dice
