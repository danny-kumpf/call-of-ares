from call_of_ares.abstract.MajorPower import MajorPower


class PushThroughThePain(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'PUSH THROUGH THE PAIN'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        #self.dice_used_this_turn = []
        #self.drawn = []

    def use(self, die):
        """
        Lost one life token. You may take up to three dice used this turn and
        place them back in your ready pool. For the remainder of the turn, you
        may only use dice on the Celt. If a previously-used die fails while
        being used for Push Through The Pain, it may not be used for purchase
        using its Fail value.
        :param die:
        :return:
        """

        roll, result = die.perform_roll(self.roll_type, self.required_roll)
        if result:
            #self.dice_used_this_turn.append(die)

            # Celt takes one damage
            self.hero.take_damage()

            # You may only use dice on the Celt for the rest of the turn
            self.player.temp_dice_action_restriction = temp_dice_action_restriction

            # Draw three dice from purchase pool
            for i in range(3):
                # print(self.dice_used_this_turn)
                die = self.master.get_die(self.player,
                                          self.validity_fn,
                                          cancel_effect='END')
                if die is None:
                    # no valid dice, or user cancelled. we're done here.
                    break

                # Remove the die from purchase pool, place in ready pool
                self.player.find_die(die).remove(die)
                self.player.ready_pool.append(die)

                # Cant use dice drawn by PTTP to use PTTP
                die.temp_roll_type_restriction = {'MAJOR_POWER'}

        return result

    def validity_fn(self, die):
        """
        Which dice can we bring back from the dead?
        :param die:
        :return:
        """
        # return (die not in self.dice_used_this_turn
        #         and die in self.player.purchase_pool)
        return die in self.player.purchase_pool


def temp_dice_action_restriction(action):
    """
    This function tells you whether an action is restricted. Restrict all dice
    actions for heroes that are not the Celt.
    :param action:
    :return:
    """
    return hasattr(action, 'hero') and action.hero.NAME != 'CELT'
