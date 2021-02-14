from call_of_ares.abstract.Token import Token
from call_of_ares.hero_actions.Move import Move


class MovementToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'PLAYER_ACTION'
        self.NAME = 'MOVEMENT TOKEN'
        self.set_text()

    def use(self):
        action = self.master.get_action(self.player,
                                        self.action_validity,
                                        cancel_effect=None)
        if action is not None:
            result = action.use(max_move=1, cancel_effect=None)
            if result >= 0:
                self.consume()

    def action_validity(self, action):
        return (isinstance(action, Move)
                and not action.is_restricted)
