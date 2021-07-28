from call_of_ares.abstract.Altar import Altar
from call_of_ares.misc.TargetingInfo import TargetingInfo
import random
import os


class DoubleFlipper(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = 'Major Altar: Double Flipper!'
        self.PHASE = 'PLAYER_ACTION'
        self.num_flips = 4
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'major_altar.png'),
            os.path.join(self.GRAPHIC_DIR, 'double_flipper_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'double_flipper_used.png')
        )

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_altars else ''
        return ('%s%s\n'
                'Range: 3 (LR)\n'
                '\n'
                'Four times, choose one of your heroes to perform an ATTACK.'
                ' Each ATTACK has a 50%% chance to HIT.'
                % (self.NAME, used_str))

    def get_target_info(self, hero_idx=0):
        if hero_idx > 1:
            raise IndexError('DoubleFlipper get_target_info index oob')
        if self.player is None or len(self.player.heroes) < 2:
            # Just in case. Both of those things can be true at times, but I
            # don't think they'd ever be true if we're here.
            return None

        hero = self.player.heroes[hero_idx]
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
                hero_idx = self.player.heroes.index(hero)
                target_info = self.get_target_info(hero_idx)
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
                # if later flips are cancelled (-1), we need to just return
                # whatever the result of the earlier flips were
                break

        if result >= 0:
            self.consume()

        return result

    def validity_fn(self, hero):
        return hero.is_alive


