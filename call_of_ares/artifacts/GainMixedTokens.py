from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.tokens.RerollToken import RerollToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
from call_of_ares.tokens.CycleDieToken import CycleDieToken
from call_of_ares.tokens.MovementToken import MovementToken
import os


class GainMixedTokens(Artifact):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.N_TYPE1 = 2
        self.N_TYPE2 = 1
        self.type1 = None
        self.type2 = None
        self.type1_name = None
        self.type2_name = None
        self.text = None

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Gain %i %s.\n'
                'Gain %i %s.'
                % (self.NAME, used_str, self.N_TYPE1, self.type1_name,
                   self.N_TYPE2, self.type2_name))

    def set_text(self):
        self.text = 'Artifact: Gain %i %s and %i %s' % (
            self.N_TYPE1, self.type1_name, self.N_TYPE2, self.type2_name)

    def _use(self):
        self.player.add_token(self.type1, self.N_TYPE1)
        self.player.add_token(self.type2, self.N_TYPE2)
        self.consume()
        return 1


class PlusOneAndMovement(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.type1 = DieRollPlusOneToken
        self.type1_name = 'DIE ROLL PLUS ONE TOKEN'
        self.N_TYPE1 = 2

        self.type2 = MovementToken
        self.type2_name = 'MOVEMENT TOKEN'
        self.N_TYPE2 = 1

        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_movement_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_movement_used.png'))
        self.set_text()


class PlusOneAndCycle(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.type1 = DieRollPlusOneToken
        self.type1_name = 'DIE ROLL PLUS ONE TOKEN'
        self.N_TYPE1 = 2

        self.type2 = CycleDieToken
        self.type2_name = 'CYCLE DIE TOKEN'
        self.N_TYPE2 = 1

        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_cycle_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_cycle_used.png'))
        self.set_text()


class RerollAndMovement(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.type1 = RerollToken
        self.type1_name = 'REROLL TOKEN'
        self.N_TYPE1 = 2

        self.type2 = MovementToken
        self.type2_name = 'MOVEMENT TOKEN'
        self.N_TYPE2 = 2

        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_movement_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_movement_used.png'))
        self.set_text()


class RerollAndCycle(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.type1 = RerollToken
        self.type1_name = 'REROLL TOKEN'
        self.N_TYPE1 = 2

        self.type2 = CycleDieToken
        self.type2_name = 'CYCLE DIE TOKEN'
        self.N_TYPE2 = 1

        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_cycle_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_cycle_used.png'))
        self.set_text()


class RerollAndPlusOne(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)

        self.type1 = RerollToken
        self.type1_name = 'REROLL TOKEN'
        self.N_TYPE1 = 2

        self.type2 = DieRollPlusOneToken
        self.type2_name = 'DIE ROLL PLUS ONE TOKEN'
        self.N_TYPE2 = 2

        # TODO GRAPHIC
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'reroll_plus_one_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'reroll_plus_one_used.png'))
        self.set_text()