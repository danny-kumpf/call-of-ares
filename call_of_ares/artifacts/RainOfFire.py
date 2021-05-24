from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.TargetingInfo import TargetingInfo
import random
import os


class RainOfFire(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Use any die for RAIN OF FIRE!'
        self.PHASE = 'PLAYER_ACTION'
        self.N_HITS = 4
        self.link_graphic(os.path.join('graphics',
                                       'board_objects',
                                       'any_die_as_minor_unused.png'))

    def _use(self):
        result = 0
        for i in range(self.N_HITS):
            self.ui.display_rain_of_fire(i+1, self.N_HITS)
            cancel_effect = None if i == 0 else 'END'

            target_info = TargetingInfo((0, 0),
                                        [0, 1, 2, 3, 4, 5, 6],
                                        self.player.heroes[0].attack.target_validity,
                                        linear=False,
                                        los=False,
                                        wrap=False)
            target = self.master.get_target(target_info,
                                            cancel_effect=cancel_effect)
            if target[1] is not None:
                this_res = random.random() >= 0.5
                self.ui.display_flipper_result(this_res)
                if this_res:
                    self.player.hit(target[1])
            else:
                # Cancelled by user
                this_res = -1

            if this_res >= 0:
                result = int(result or this_res)
            elif i == 0:
                # first flip was canceled
                result = -1
                break
            else:
                # if the second flip is cancelled (-1), we need to just return
                # whatever the result of the first roll was. So, no-op.
                pass

        if result >= 0:
            self.consume()

        return result

    def validity_fn(self, hero):
        return hero.is_alive and not hero.attack.is_restricted


