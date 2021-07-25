from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.Hero import Hero
import random
import os


class Flipper(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Flipper!'
        self.PHASE = 'PLAYER_ACTION'
        self.num_flips = 2
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'flipper_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'flipper_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                'Range: 3 (LR)\n'
                '\n'
                'Twice, choose one of your heroes to perform an ATTACK.'
                ' Each ATTACK has a 50%% chance to HIT.'
                % (self.NAME, used_str))

    def get_target_info(self, hero=None):
        if hero is not None and not isinstance(hero, Hero):
            raise TypeError('Flipper get_target_info takes Hero')
        if self.is_hidden or hero is None:
            return None
        return TargetingInfo(hero.position,
                             [1, 2, 3],
                             hero.attack.target_validity,
                             linear=True,
                             los=False,
                             wrap=False)

    def _use(self):
        result = 0
        for i in range(self.num_flips):
            self.ui.display_flipper(i+1, self.num_flips)
            cancel_effect = None if i == 0 else 'END'
            hero = self.master.get_hero(self.player,
                                        self.validity_fn,
                                        cancel_effect=cancel_effect)
            if hero is None:
                # Cancelled by user
                this_res = -1
            else:
                target_info = self.get_target_info(hero)
                self.ui.display_range(target_info, targeting=True)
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


