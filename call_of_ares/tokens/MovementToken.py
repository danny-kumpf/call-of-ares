from call_of_ares.abstract.Token import Token


class MovementToken(Token):
    def __init__(self, player, n):
        super().__init__(player, n)
        self.PHASE = 'PLAYER_ACTION'
        self.NAME = 'MOVEMENT TOKEN'
        self.set_text()
        self.link_graphic()

    def get_description(self):
        return ('%s\n'
                '\n'
                'Move 1 of your heroes 1 tile.'
                % (self.NAME))

    def _use(self):
        hero = self.master.get_hero(self.player,
                                    self.hero_validity,
                                    cancel_effect=None)
        if hero is not None:
            result = hero.move.use(max_move=1, cancel_effect=None)
            if result == 1:
                self.consume()

    def hero_validity(self, hero):
        return hero.is_alive and not hero.move.is_restricted
