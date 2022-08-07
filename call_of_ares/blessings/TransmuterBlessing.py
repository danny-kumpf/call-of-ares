from call_of_ares.abstract.Blessing import Blessing


class TransmuterBlessing(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.COST = 0

    def get_text(self):
        dice = self.get_valid_dice()
        usable = 'any die' if dice is None else 'a %s die' % ' or '.join(dice)
        types = self.get_valid_roll_types()
        use_for = ('any action' if len(types) == 7
                   else 'a %s roll' % ' or '.join(types))
        return 'Use %s for %s' % (usable, use_for)

    def get_description(self):
        cost_str = ('' if self.get_cost() == 0
                    else 'COST: $%i/use\n' % self.get_cost())
        return ('%s\n'
                '%s'
                '\n'
                '%s.'
                % (self.NAME, cost_str, self.get_text()))

    def get_cost(self):
        return self.COST

    def _use(self):
        self.is_being_used = True
        valid_dice = self.player.get_valid_dice(self.dice_validity)
        validated_input = self.ui.prompt_from_list(
            valid_dice,
            'Your Dice (to TRANSMUTE):',
            '(%s): Select a die' % self.NAME,
            cancel_effect=None
        )
        if validated_input is not None:
            die = valid_dice[validated_input]
            result = die.use(
                roll_types=self.get_valid_roll_types())
            if result >= 0:
                if self.get_cost() > 0:
                    self.player.money -= self.get_cost()
                    self.ui.display_spend_money(self.get_cost(), self.player)
                self.consume()
        self.is_being_used = False

    def dice_validity(self, die):
        return (die in self.player.ready_pool
                and (self.get_valid_dice() is None
                     or die.NAME in self.get_valid_dice()))

    def get_valid_roll_types(self):
        # SUBCLASSES OVERRIDE
        pass

    def get_valid_dice(self):
        # SUBCLASSES OVERRIDE
        pass


class AnyDieAsAttack(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_any_die_as_attack.png')

    def get_valid_dice(self):
        return None  # any die

    def get_valid_roll_types(self):
        return ['ATTACK']


class AnyDieAsSearch(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_any_die_as_search.png')

    def get_valid_dice(self):
        return None  # any die

    def get_valid_roll_types(self):
        return ['SEARCH_ARTIFACT', 'SEARCH_CROWN']


# TODO
class AnyDieAsMinorOrAltar(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_any_die_as_minor.png')
        self.COST = 2

    def get_valid_dice(self):
        return None  # any die

    def get_valid_roll_types(self):
        return ['MINOR_POWER', 'SEARCH_ALTAR']


# TODO
class AnyDieAsAnyAction(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_any_die_as_any_action.png')
        self.COST = 5

    def get_valid_dice(self):
        return None  # any die

    def get_valid_roll_types(self):
        return ['MOVE', 'ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN',
                'MINOR_POWER', 'SEARCH_ALTAR', 'MAJOR_POWER']


class AnyDieAsAttackOrSearch(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_any_die_atk_search.png')

    def get_valid_dice(self):
        return None  # any die

    def get_valid_roll_types(self):
        return ['ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN']


class BlueAsYellow(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_blue_as_yellow.png')
        self.COST = 1

    def get_valid_dice(self):
        return ['BLUE']

    def get_valid_roll_types(self):
        return ['MINOR_POWER', 'SEARCH_ALTAR']


class RedAsYellow(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_red_as_yellow.png')
        self.COST = 1

    def get_valid_dice(self):
        return ['RED']

    def get_valid_roll_types(self):
        return ['MINOR_POWER', 'SEARCH_ALTAR']


class YellowAsWild(TransmuterBlessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = self.get_text()
        self.link_graphic('blessing_yellow_as_wild.png')
        self.COST = 4

    def get_valid_dice(self):
        return ['YELLOW']

    def get_valid_roll_types(self):
        return ['MOVE', 'ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN',
                'MINOR_POWER', 'SEARCH_ALTAR', 'MAJOR_POWER']
