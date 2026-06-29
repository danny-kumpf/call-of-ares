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
            1: BlueDie.BlueDie, 2: RedDie.RedDie, 3: YellowDie.YellowDie,
            4: YellowDie.YellowDie, 5: GreenDie.GreenDie, 6: PinkDie.PinkDie}

        self.die_type_map_no_green = {
            1: BlueDie.BlueDie, 2: RedDie.RedDie, 3: YellowDie.YellowDie,
            4: YellowDie.YellowDie, 5: YellowDie.YellowDie, 6: YellowDie.YellowDie}

    def get_description(self):
        # TODO: this isn't coding what I mean; brittle if the maps change.
        disp_str = ('1=BLUE,  2=RED,  3=YELLOW,\n'
                    '4=YELLOW, 5=YELLOW*, 6=YELLOW*\n')
        if self.player is None or self.player.victory_tokens > 0:
            disp_str = ('1=BLUE,  2=RED,  3=YELLOW,\n'
                      '4=YELLOW, 5=GREEN, 6=PINK\n')
        return ('(%s) %s\n'
                '\n'
                'Gain a new die to your READY POOL according'
                ' to your roll:\n'
                '%s'
                'You may not use the gained die to use ROMAN ENGINEERING this'
                ' turn.\n'
                '*Victory Token restriction to gain GREEN dice still'
                ' applies.'
                % (self.hero.NAME, self.NAME, disp_str))

    def _use(self, die):
        roll, result = die.perform_roll(self.roll_type, allow_fail=True)
        if result == 1:  # success
            map_to_use = (self.die_type_map
                          if self.player.victory_tokens > 0
                          else self.die_type_map_no_green)
            new_die = map_to_use[roll](self.master)

            # Restrict this die to not be usable for ROMAN_ENGINEERING
            new_die.temp_dice_action_restriction = is_roman_engineering

            self.player.add_die(new_die, 'READY')

        return result


def is_roman_engineering(action):
    """
    This function tells you whether an action is restricted. Restrict the die to
    not be usable for RomanEngineering
    :param action:
    :return:
    """
    return isinstance(action, RomanEngineering)
