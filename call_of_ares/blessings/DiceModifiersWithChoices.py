from call_of_ares.abstract.Blessing import Blessing
from call_of_ares.misc.PopUpAction import PopUpAction

class DiceModifier(Blessing):
    def __init__(self, master):
        super().__init__(master)
        self.PHASE = 'FAILED_ROLL'
        self.choices = [PopUpAction(None, 'RR', master=master),
                        PopUpAction(None, '+1', master=master)]

        self.text = None

    def get_description(self):
        if self.get_valid_dice() is not None:
            to_mod = ' or '.join(self.get_valid_dice()) + ' die'
        elif self.get_valid_roll_types() is not None:
            to_mod = ' or '.join(self.get_valid_roll_types()) + ' roll'
        return ('%s\n'
                '\n'
                'Choose 1: Reroll or add 1 to a %s'
                % (self.NAME, to_mod))

    def set_player(self, player):
        self.player = player
        for c in self.choices:
            c.set_player(player)

    def _use(self, die):
        validated_input = self.ui.prompt_from_list(
            self.choices,
            'Choices:',
            '(%s): Choose dice modification' % self.NAME,
            cancel_effect=None,
            to_string=(lambda x: x.NAME)
        )
        if validated_input is not None:
            if validated_input == 0:
                die.roll()
            else:
                die.set_value(die.value + 1)  # Default I guess
            self.consume()

    def get_valid_roll_types(self):
        # SUBCLASSES OVERRIDE
        pass

    def get_valid_dice(self):
        # SUBCLASSES OVERRIDE
        pass


class ModifyGreenOrPink(DiceModifier):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Re-roll or add 1 to a GREEN or PINK die'
        self.link_graphic('blessing_mod_green_pink.png')

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        return {'GREEN', 'PINK'}


class ModifyMajorPowerRoll(DiceModifier):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Re-roll or add 1 to a MAJOR POWER roll'
        self.link_graphic('blessing_mod_major_power.png')

    def get_valid_roll_types(self):
        return {'MAJOR_POWER'}

    def get_valid_dice(self):
        # Any die is valid
        return None


class ModifyMinorPowerRoll(DiceModifier):
    def __init__(self, player):
        super().__init__(player)
        self.text = ('Blessing: Re-roll or add 1 to a MINOR POWER roll or'
                     ' SEARCH ALTAR roll')
        self.link_graphic('blessing_mod_mp_altar.png')

    def get_valid_roll_types(self):
        return {'MINOR_POWER', 'SEARCH_ALTAR'}

    def get_valid_dice(self):
        # Any die is valid
        return None


class ModifyRedOrBlue(DiceModifier):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Re-roll or add one to a RED or BLUE die'
        self.link_graphic('blessing_modify_red_or_blue.png')

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        return {'RED', 'BLUE'}


class ModifySearchOrAttack(DiceModifier):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Re-roll or add one to a SEARCH or ATTACK roll'
        self.link_graphic('blessing_modify_atk_or_search.png')

    def get_valid_roll_types(self):
        # Any roll type is valid
        return {'ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN'}

    def get_valid_dice(self):
        # Any die is valid
        return None


class ModifyYellow(DiceModifier):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Re-roll or add 1 to a YELLOW die'
        self.link_graphic('blessing_modify_yellow.png')

    def get_valid_roll_types(self):
        # Any roll type is valid
        return None

    def get_valid_dice(self):
        return {'YELLOW'}