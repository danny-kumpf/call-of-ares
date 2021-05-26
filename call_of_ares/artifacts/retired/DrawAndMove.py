from call_of_ares.abstract.Artifact import Artifact


class DrawAndMove(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = ('Artifact: Draw a die. At the end of the turn, before\n   '
                     '    drawing your next set of dice, move a WHITE, BLUE, or\n'
                     '       RED die from your Spent Pool to your Ready Pool.')
        self.PHASE = 'PLAYER_ACTION'

    def _use(self):
        self.player.draw_dice(1)

        # Give the player a function to execute at the end of turn
        self.player.end_turn_functions.append(self.end_turn_function)
        self.consume()

    def end_turn_function(self):
        """
        Move a red, white, or blue die from spent to ready
        :return:
        """
        self.ui.display_dice_move(self.player)
        valid_dice = self.player.get_valid_dice(self.validity_fn)
        if len(valid_dice) > 0:
            die = self.master.get_die(None, None,
                                      dice=valid_dice,
                                      cancel_effect='FORCE')
            if die is None:  # turn timed out
                die = valid_dice[0]
            self.player.ready_pool.append(die)
            self.player.spent_pool.remove(die)
            self.ui.display_dice_draw(self.player, [die])

    def validity_fn(self, die):
        return (die.NAME in {'RED', 'WHITE', 'BLUE'}
                and die in self.player.spent_pool)
