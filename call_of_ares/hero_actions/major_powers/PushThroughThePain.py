from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.abstract.Die import Die
import types


class PushThroughThePain(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'PUSH THROUGH THE PAIN'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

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
                self.player.ready_pool.append(die)

                # Add a temporary consume method for this die to make it
                # always spend for its success value. This method is deleted
                # when the die is consumed.
                #die.temp_consume = types.MethodType(temp_consume, die)
                die.consume_for = 1

        return result

    def validity_fn(self, die):
        return (die.NAME not in {'GREEN', 'PINK'}
                and (die in self.player.purchase_pool_success
                     or die in self.player.purchase_pool_fail))


def temp_consume(self, result):
    """
    Create a temporary consume method that forces dice to be spent for their
    success value, regardless of result
    :param die:
    :return:
    """
    self._consume(1)


def temp_dice_action_validity(self, action):
    return (action.PHASE == 'DICE_ACTION'
            and self.NAME in action.get_valid_dice()
            and not action.is_restricted
            and (not hasattr(action, 'hero') or action.hero.NAME == 'CELT'))
