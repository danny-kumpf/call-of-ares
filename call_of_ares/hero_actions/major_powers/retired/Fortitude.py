from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.abstract.Action import Action
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.misc.PopUpAction import PopUpAction


class Fortitude(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 4
        self.NAME = 'FORTITUDE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.drawn_dice = []
        self.uses_this_turn = 0
        self.choices = []

    def get_description(self):
        return ('(%s) %s\n'
                '          Roll: %i\n'
                'Used this turn: %i\n'
                '\n'
                'Choose 1: Draw 2 dice, or move 2 dice from your SPENT pool to'
                ' your READY pool. Then (for either choice), set one of them to'
                ' any value. You may use this power up to twice per turn.'
                % (self.hero.NAME, self.NAME, self.required_roll,
                   self.uses_this_turn))

    def set_player(self, player):
        super().set_player(player)
        self.choices = [PopUpAction(self.player, 'BAG'),
                        PopUpAction(self.player, 'SPENT')]

    def _use(self, die):
        """
        Draw two dice. Choose one and set it to any value. Place the other in
        your spent pool.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type, self.required_roll)
        if result:
            self.uses_this_turn += 1
            if self.uses_this_turn >= 2:
                self.is_restricted = True

            # This loop continues until the player has either:
            # (a) chosen to draw 2 dice, or
            # (b) chosen to take 2 from spent, AND selected two valid dice
            selections_complete = False
            while not selections_complete:
                self.drawn_dice = []

                # Choose whether to draw or take from spent
                validated_input = self.ui.prompt_fortitude(
                    self.choices, self.player, cancel_effect='FORCE')
                if validated_input is None:  # turn timed out.
                    return 0  # we can fail here, since we didnt draw any dice

                if validated_input == 0:
                    # Draw two dice
                    self.drawn_dice = self.player.draw_dice(2)
                    selections_complete = True
                elif validated_input == 1:
                    # Twice, get a die from the spent pool
                    for i in range(2):
                        valid_dice = [d for d in self.player.spent_pool
                                      if self.spent_validity_fn(d)]
                        validated_input = self.ui.prompt_from_list(
                            valid_dice,
                            'Spent pool (for FORTITUDE):',
                            'Select a die to bring back (%i/2)' % (i+1),
                            cancel_effect='FORCE'
                        )
                        if validated_input is None:
                            break
                        else:
                            self.drawn_dice.append(valid_dice[validated_input])

                    if len(self.drawn_dice) == 2:
                        for die in self.drawn_dice:
                            self.player.move_die_to(die, 'READY')
                        selections_complete = True

            # Set one die to any value
            self.ui.display_fortitude_text()
            if len(self.drawn_dice) > 0:
                validated_input = self.ui.prompt_from_list(
                    self.drawn_dice,
                    'Drawn dice (to SET):',
                    'Select a drawn die to SET',
                    cancel_effect='FORCE'
                )
                if validated_input is None:  # turn timed out
                    validated_input = 0
                die_to_set = self.drawn_dice[validated_input]

                value = self.ui.prompt_set_die(die_to_set, cancel_effect='FORCE')
                if value is None:  # turn timed out
                    value = 6
                die_to_set.set(value)

                # Mark the dice as drawn
                for die in self.drawn_dice:
                    die.set_is_drawn(True)

        self.drawn_dice = []  # reset this. doesn't really matter
        return result

    def set_validity_fn(self, die):
        """
        Which dice can we set? Return True only for those dice we just drew
        :param die:
        :return:
        """
        return die in self.drawn_dice

    def spent_validity_fn(self, die):
        """
        Which dice can we select from the spent pool to bring back?
        :param die:
        :return:
        """
        return die in self.player.spent_pool and die not in self.drawn_dice

# OBSOLETE below here, I believe
class DrawFromBag(Action):
    """
    Set a die to this value
    """
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'BAG'
        self.text = self.NAME
        self.link_grpahic()

    def get_text(self):
        return self.text

    def link_grpahic(self):
        self.graphic = BoxWithText(
            self.master.grm,
            size=(80, 65),
            color=(150, 150, 150),
            text=self.NAME,
            text_sz=30,
            text_clr=(0, 0, 0),
            game_obj=self
        )


class DrawFromSpent(Action):
    """
    Set a die to this value
    """
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'SPENT'
        self.text = self.NAME
        self.link_grpahic()

    def get_text(self):
        return self.text

    def link_grpahic(self):
        self.graphic = BoxWithText(
            self.master.grm,
            size=(80, 65),
            color=(150, 150, 150),
            text=self.NAME,
            text_sz=30,
            text_clr=(0, 0, 0),
            game_obj=self
        )


# From UserInterface. Moved here when this power was retired.
def prompt_fortitude(self, choices, player, cancel_effect=None):
    info_str = 'Draw 2 dice, or place 2 dice from your spent pool into your ready pool'
    header_str = 'FORTITUDE choices'
    prompt_str = 'Select an option'
    print('\n%s:' % info_str)
    print('    0: Draw 2 dice')
    spent_strs = [player.spent_pool[idx].text
                  for idx in range(len(player.spent_pool))]
    if len(spent_strs) == 0:
        spent_str = '    1: (No dice in Spent Pool)'
    else:
        print_strs = ['    1: Choose two dice from Spent Pool. Dice:']
        for idx in range(len(spent_strs)):
            print_strs.append('       %s' % spent_strs[idx])
        spent_str = '\n'.join(print_strs)
    print(spent_str)

    self.begin_prompt(choices, header_str, prompt_str, info=info_str,
                      cancel_effect=cancel_effect)
    raw_input = self.get_raw_input('%s >> ' % prompt_str)
    self.end_prompt()

    validated_input = self.validate_response(
        raw_input,
        [0, 1],
        cancel_effect,
        self.prompt_fortitude,
        *[player, cancel_effect]
    )
    return validated_input
