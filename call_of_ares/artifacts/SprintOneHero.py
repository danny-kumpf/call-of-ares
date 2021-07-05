from call_of_ares.abstract.Artifact import Artifact
import os


class SprintOneHero(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.PHASE = 'PLAYER_ACTION'
        self.MAX_MOVE = 6
        self.text = ('Artifact: Move one of your heroes up to %i spaces.'
                     % self.MAX_MOVE)
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'sprint_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'sprint_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Move 1 of your heroes up to %i tiles.'
                % (self.NAME, used_str, self.MAX_MOVE))

    def _use(self):
        cancel_effect = None
        hero = self.master.get_hero(self.player,
                                    self.validity_fn,
                                    cancel_effect=cancel_effect)
        result = -1
        if hero is not None:
            result = hero.move.use(max_move=self.MAX_MOVE,
                                   cancel_effect=cancel_effect)
            if result > 0:
                self.consume()
        return result

    def validity_fn(self, hero):
        return (hero.is_alive
                and not hero.move.is_restricted)
