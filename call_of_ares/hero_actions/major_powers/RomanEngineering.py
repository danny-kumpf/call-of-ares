from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.misc.DicePurchasing import UpgradeAction
from call_of_ares.misc.PopUpAction import PopUpAction
import call_of_ares.dice.WhiteDie as WhiteDie
import call_of_ares.dice.BlueDie as BlueDie
import call_of_ares.dice.RedDie as RedDie
import call_of_ares.dice.YellowDie as YellowDie
import call_of_ares.dice.GreenDie as GreenDie
import call_of_ares.dice.PinkDie as PinkDie


class RomanEngineering(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [1, 2, 3, 4, 5, 6]
        self.NAME = 'ROMAN ENGINEERING'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.die_type_map = {
            1: WhiteDie.WhiteDie, 2: BlueDie.BlueDie, 3: RedDie.RedDie,
            4: YellowDie.YellowDie, 5: GreenDie.GreenDie, 6: GreenDie.GreenDie}

    def get_description(self):
        return ('(%s) %s\n'
                '\n'
                'Draw a die. Then gain a new die to your READY POOL according'
                ' to your roll:\n'
                '1=WHITE,  2=BLUE,  3=RED,\n'
                '4=YELLOW, 5=GREEN, 6=GREEN\n'
                'You may not use the gained die to use ROMAN ENGINEERING this'
                ' turn.'
                % (self.hero.NAME, self.NAME))

    def _use(self, die):
        drawn = self.player.draw_dice(1)
        if len(drawn) > 0:
            drawn[0].set_is_drawn(True)
        roll, result = die.perform_roll(self.roll_type, allow_fail=True)
        if result == 1:  # success
            new_die = self.die_type_map[roll](self.master)

            # Restrict this die to not be usable for ROMAN_ENGINEERING
            new_die.temp_dice_action_restriction = is_roman_engineering

            self.player.add_die(new_die, 'READY')

        return result


def is_roman_engineering(action):
    """
    This function tells you whether an action is restricted. Restrict the die to
    not be usable for ROMAN_ENGINEERING
    :param action:
    :return:
    """
    return action.NAME == "ROMAN ENGINEERING"
