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
        self.N_MODS = 2
        self.N_UTIL = 1
        self.modifier_type = None
        self.utility_type = None
        self.modifier_name = None
        self.utility_name = None
        self.text = None

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Gain %i %s.\n'
                'Gain %i %s.'
                % (self.NAME, used_str, self.N_MODS, self.modifier_name,
                   self.N_UTIL, self.utility_name))

    def set_text(self):
        self.text = 'Artifact: Gain %i %s and %i %s' % (
            self.N_MODS, self.modifier_name, self.N_UTIL, self.utility_name)

    def _use(self):
        self.player.add_token(self.modifier_type, self.N_MODS)
        self.player.add_token(self.utility_type, self.N_UTIL)
        self.consume()
        return 1


class PlusOneAndMovement(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.modifier_type = DieRollPlusOneToken
        self.utility_type = MovementToken
        self.modifier_name = 'DIE ROLL PLUS ONE TOKEN'
        self.utility_name = 'MOVEMENT TOKEN'
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_movement_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_movement_used.png'))
        self.set_text()


class PlusOneAndCycle(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.modifier_type = DieRollPlusOneToken
        self.utility_type = CycleDieToken
        self.modifier_name = 'DIE ROLL PLUS ONE TOKEN'
        self.utility_name = 'CYCLE DIE TOKEN'
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_cycle_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'plus_one_and_cycle_used.png'))
        self.set_text()


class RerollAndMovement(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.modifier_type = RerollToken
        self.utility_type = MovementToken
        self.modifier_name = 'REROLL TOKEN'
        self.utility_name = 'MOVEMENT TOKEN'
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_movement_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_movement_used.png'))
        self.set_text()


class RerollAndCycle(GainMixedTokens):
    def __init__(self, player):
        super().__init__(player)
        self.modifier_type = RerollToken
        self.utility_type = CycleDieToken
        self.modifier_name = 'REROLL TOKEN'
        self.utility_name = 'CYCLE DIE TOKEN'
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_cycle_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'reroll_and_cycle_used.png'))
        self.set_text()
