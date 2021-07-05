from call_of_ares.abstract.Blessing import Blessing
from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.abstract.MinorPower import MinorPower


class RedAsMinorPower(DiceAction, Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Blessing: Use any die to ATTACK or SEARCH'
        self.valid_dice = {'WHITE', 'BLUE', 'RED', 'YELLOW', 'GREEN', 'PINK'}
        self.link_graphic('blessing_any_die_atk_search.png')

    def get_description(self):
        return ('%s\n'
                '\n'
                'Use any die to ATTACK or SEARCH.'
                % (self.NAME))

    def _use(self):
        valid_dice = self.player.get_valid_dice(self.dice_validity)
        validated_input = self.ui.prompt_from_list(
            valid_dice,
            'Your Dice:',
            '(%s): Select a die' % self.NAME,
            cancel_effect=None
        )
        if validated_input is not None:
            die = valid_dice[validated_input]
            result = die.use(
                roll_types={'ATTACK', 'SEARCH_ARTIFACT', 'SEARCH_CROWN'})
            if result >= 0:
                self.consume()

    def dice_validity(self, die):
        return die in self.player.ready_pool and die.NAME in self.valid_dice

