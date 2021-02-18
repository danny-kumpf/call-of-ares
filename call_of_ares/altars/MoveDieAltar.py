from call_of_ares.abstract.Altar import Altar
import os


class MoveDieAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = ('Major Altar: Move any die from your Spent Pool to your'
                     ' Ready Pool')
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.sprite_path = os.path.join(
            'graphics', 'board_objects', 'major_altar.png')
        self.link_graphic()

    def use(self):
        self.ui.display_dice_move(self.player)
        die = self.master.get_die(self.player,
                                  self.validity_fn,
                                  cancel_effect=None)
        if die is not None:
            self.player.ready_pool.append(die)
            self.player.spent_pool.remove(die)
            self.ui.display_dice_draw(self.player, [die])
            self.consume()

    def validity_fn(self, die):
        return die in self.player.spent_pool
