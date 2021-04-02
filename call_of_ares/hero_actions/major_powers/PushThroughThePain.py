from call_of_ares.abstract.MajorPower import MajorPower


class PushThroughThePain(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'PUSH THROUGH THE PAIN'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.uses_this_turn = 0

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
            self.uses_this_turn += 1
            if self.uses_this_turn >= 2:
                self.is_restricted = True

            # Celt takes one damage
            self.hero.take_damage()

            # You may only use dice on the Celt for the rest of the turn
            self.player.temp_dice_action_validity = temp_dice_action_validity

            # Draw three dice from purchase pool
            for i in range(3):
                die = self.master.get_die(self.player,
                                          self.validity_fn,
                                          cancel_effect='END')
                if die is None:
                    # no valid dice, or user cancelled. we're done here.
                    break

                # Remove the die from purchase pool, place in ready pool
                if die in self.player.purchase_pool_success:
                    self.player.purchase_pool_success.remove(die)
                elif die in self.player.purchase_pool_fail:
                    self.player.purchase_pool_fail.remove(die)
                elif die in self.player.purchase_pool_zero:
                    self.player.purchase_pool_zero.remove(die)
                self.player.ready_pool.append(die)

                # Force this die to consume for its success value
                die.consume_result = 1

        return result

    def validity_fn(self, die):
        return (die.NAME not in {'GREEN', 'PINK'}
                and (die in self.player.purchase_pool_success
                     or die in self.player.purchase_pool_fail
                     or die in self.player.purchase_pool_zero))


def temp_dice_action_validity(self, action):
    return (action.PHASE == 'DICE_ACTION'
            and self.NAME in action.get_valid_dice()
            and not action.is_restricted
            and (not hasattr(action, 'hero') or action.hero.NAME == 'CELT'))
