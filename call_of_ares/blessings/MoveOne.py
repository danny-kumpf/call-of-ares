from call_of_ares.abstract.Blessing import Blessing


class MoveOne(Blessing):
    def __init__(self, master):
        super().__init__(master)
        self.COST = 1
        self.text = ('Blessing ($%i): Move one of your heroes 1 tile'
                     % self.get_cost())
        self.PHASE = 'PLAYER_ACTION'
        self.link_graphic('blessing_move_one.png')

    def get_description(self):
        return ('%s\n'
                'COST: $%i/use\n'
                '\n'
                'Move one of your heroes 1 tile.'
                % (self.NAME, self.get_cost()))

    def get_cost(self):
        return self.COST

    def _use(self):
        hero = self.master.get_hero(self.player,
                                    self.hero_validity,
                                    cancel_effect=None)
        if hero is not None:
            result = hero.move.use(max_move=1, cancel_effect=None)
            if result == 1:
                self.player.money -= self.get_cost()
                self.ui.display_spend_money(self.get_cost(), self.player)
                self.consume()

    def hero_validity(self, hero):
        return hero.is_alive and not hero.move.is_restricted
