from call_of_ares.abstract.Blessing import Blessing


class MoveOne(Blessing):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Blessing: Move one of your heroes 1 tile'
        self.PHASE = 'PLAYER_ACTION'
        self.link_graphic('blessing_move_one.png')

    def get_description(self):
        return ('%s\n'
                '\n'
                'Move one of your heroes 1 tile.'
                % self.NAME)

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
