from call_of_ares.abstract.MajorPower import MajorPower


class PushThroughThePain(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'PUSH THROUGH THE PAIN'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        #self.dice_used_this_turn = []
        #self.drawn = []

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i\n'
                '\n'
                'Lose one life. Move up to 3 dice from your USED pool to'
                ' your READY pool. You may only use these dice on the CELT.'
                ' When rolling these dice, add 1 to the die roll. You may not'
                ' use these dice to use %s.'
                % (self.hero.NAME, self.NAME, self.required_roll, self.NAME))

    def _use(self, die):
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
                validated_input = self.ui.prompt_from_list(
                    self.player.purchase_pool,
                    'Dice used this turn (%s):' % self.NAME,
                    'Select a die to bring back (%i/3)' % (i+1),
                    cancel_effect='FORCE'
                )
                if validated_input is None:
                    # no valid dice, or user cancelled. we're done here.
                    break
                die = self.player.purchase_pool[validated_input]

                # Remove the die from purchase pool, place in ready pool
                self.player.move_die_to(die, 'READY')

                # Cant use dice drawn by PTTP to use PTTP
                die.temp_roll_type_restriction = {'MAJOR_POWER'}

                # Can only use dice drawn by PTTP on the celt
                die.temp_dice_action_restriction = temp_dice_action_restriction

                # Add one to every die roll
                die.modifier += 1

        return result


def temp_dice_action_restriction(action):
    """
    This function tells you whether an action is restricted. Restrict all dice
    actions for heroes that are not the Celt.
    :param action:
    :return:
    """
    return hasattr(action, 'hero') and action.hero.NAME != 'CELT'
