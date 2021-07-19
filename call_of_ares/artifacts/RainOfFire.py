from call_of_ares.abstract.Action import Action
from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.TargetingInfo import TargetingInfo
import random
import os


class RainOfFireArtifact(Artifact):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Artifact: Use any die for RAIN OF FIRE!'
        self.PHASE = 'PLAYER_ACTION'
        self.rain_of_fire = RainOfFire(self.master)
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'rain_of_fire_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'rain_of_fire_used.png'))

    def get_description(self):
        if self.is_hidden:
            return self.NAME
        used_str = ' (USED)' if self in self.player.used_artifacts else ''
        return ('%s%s\n'
                '\n'
                'Use any die for:\n'
                '%s'
                % (self.NAME, used_str, self.rain_of_fire.get_description()))

    def get_target_info(self):
        if self.is_hidden:
            return None
        else:
            return self.rain_of_fire.get_target_info()

    def _use(self):
        valid_dice = self.player.get_valid_dice(self.dice_validity)
        validated_input = self.ui.prompt_from_list(
            valid_dice,
            'Your Dice (for %s):' % self.rain_of_fire.NAME,
            '(%s): Select a die' % self.NAME,
            cancel_effect=None
        )
        result = -1
        if validated_input is not None:
            die = valid_dice[validated_input]
            result = die.use(use_for=self.rain_of_fire)
            if result >= 0:
                self.consume()
        return result

    def set_player(self, player):
        super().set_player(player)
        self.rain_of_fire.set_player(player)

    def dice_validity(self, die):
        return (die in self.player.ready_pool
                and not die.is_being_used)


class RainOfFire(Action):
    def __init__(self, master):
        super().__init__(None, master=master)
        self.required_roll = 5
        self.N_HITS = 3
        self.NAME = 'RAIN OF FIRE'
        self.text = 'Use %s' % (self.NAME)
        self.roll_type = 'MINOR_POWER'
        self.already_targeted = []

    def get_description(self):
        return ('%s\n'
                ' Roll: %s\n'
                'Range: Inf (NLR)'
                '\n'
                'Up to %i times, perform an ATTACK (as a MINOR_POWER roll). You'
                ' may not target the same hero more than once.'
                % (self.NAME, '/'.join([str(self.required_roll)]*self.N_HITS),
                   self.N_HITS))

    def get_target_info(self):
        return TargetingInfo((0, 0),
                             [0, 1, 2, 3, 4, 5, 6, 7],  # just in case
                             self.target_validity,
                             linear=False,
                             los=False,
                             wrap=False)

    def _use(self, die):
        self.already_targeted = []
        atk = self.player.heroes[0].attack
        result = 0
        for i in range(self.N_HITS):
            self.ui.display_rain_of_fire(i, self.N_HITS)
            cancel_effect = None if i == 0 else 'END'
            target_info = self.get_target_info()
            self.ui.display_range(target_info, targeting=True)
            this_res = atk.use(die,
                               target_info=target_info,
                               required_roll=self.required_roll,
                               roll_type=self.roll_type,
                               cancel_effect=cancel_effect)
            if this_res >= 0:
                result = int(result or this_res)
                self.already_targeted.append(atk.last_hero_targeted)
            elif i == 0:
                # first attack was canceled
                result = -1
                break
            else:
                # if later rolls are cancelled (-1), we need to just return
                # whatever the result of the earlier rolls were.
                break

        return result

    def target_validity(self, entities):
        """
        Similar to the general attack target valididty, but with the extra
        restriction that we can't target the same hero more than once per use.
        :param entities:
        :return:
        """
        valid, hero = self.player.heroes[0].attack.target_validity(entities)
        if hero in self.already_targeted:
            hero = None
            valid = False
        return valid, hero