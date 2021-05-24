from call_of_ares.abstract.Artifact import Artifact


class MoveBothHeroes(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Move each of your heroes up to 3 spaces.'
        self.PHASE = 'PLAYER_ACTION'
        self.moved_already = set()

    def _use(self):
        while len(self.moved_already) < 2:
            cancel_effect = None if len(self.moved_already) == 0 else 'END'
            hero = self.master.get_hero(self.player,
                                        self.validity_fn,
                                        cancel_effect=cancel_effect)
            if hero is not None:
                result = hero.move.use(max_move=3, cancel_effect=cancel_effect)
                if result > 0:
                    self.moved_already.add(hero)
                else:
                    break
            else:
                break

        if len(self.moved_already) > 0:
            self.moved_already = set()  # clear this, but doesnt really matter
            self.consume()

    def validity_fn(self, hero):
        return (hero.is_alive
                and not hero.move.is_restricted
                and hero not in self.moved_already)

