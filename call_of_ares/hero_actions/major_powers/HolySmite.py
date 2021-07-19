from call_of_ares.abstract.MajorPower import MajorPower
from call_of_ares.misc.TargetingInfo import TargetingInfo


class HolySmite(MajorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 4
        self.NAME = 'HOLY SMITE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.N_ATTACKS = 3
        self.BLESSING_LIMIT = 7

    def get_description(self):
        n_blessings = (0 if self.player is None
                       else (len(self.player.blessings)
                             + len(self.player.used_blessings)))
        return ('(%s) %s\n'
                '     Roll: %i/%i/%i\n'
                '    Range: 1 (NLR, LOS)\n'
                'BLESSINGS: %i/%i\n'
                '\n'
                'Three times, perform an ATTACK. If you have %i or more'
                ' BLESSINGS, then: Before each attack, you may use any'
                ' of your BLESSINGS to move the %s one tile each.'
                % (self.hero.NAME, self.NAME, self.required_roll,
                   self.required_roll, self.required_roll, n_blessings,
                   self.BLESSING_LIMIT, self.BLESSING_LIMIT, self.hero.NAME))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [1],
                             self.hero.attack.target_validity,
                             linear=False,
                             los=True,
                             wrap=False)

    def _use(self, die):
        """
        Range 1 triple attack. If you have >=7 blessings, you may flip over
        unused blessings in between attacks to move one space each.
        :param die:
        :return:
        """

        result = -1
        for i in range(self.N_ATTACKS):
            if (
                (len(self.player.blessings)
                 + len(self.player.used_blessings)) >= self.BLESSING_LIMIT
            ):
                moved = self.move_with_blessings(i)
                if moved and result < 0:
                    # If we move, the attack can no longer be cancelled.
                    result = 0

            cancel_effect = None if result < 0 else 'END'

            target_info = self.get_target_info()
            self.ui.display_range(target_info, targeting=True)
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=self.required_roll,
                                            roll_type=self.roll_type,
                                            cancel_effect=cancel_effect)
            if this_res >= 0:
                if result < 0:
                    result = this_res
                else:
                    result = int(result or this_res)
            else:
                # if attacks are cancelled (-1), we need to just return
                # whatever the result of the earlier rolls/moves were
                break

        return result

    def move_with_blessings(self, i):
        # You may use any blessing to move the TEMPLAR one space
        moved = False
        blessings = [b for b in self.player.blessings if not b.is_being_used]
        while len(blessings) > 0:
            # flip over a blessing to move
            self.ui.display_determined_attack()
            validated_input = self.ui.prompt_from_list(
                blessings,
                'Your unused blessings:',
                ('Use a blessing to MOVE (any other input continues attack)'
                 ' (%i/%i)' % (i+1, self.N_ATTACKS)),
                cancel_effect='CONT')
            if validated_input is not None:
                move_res = self.hero.move.use(max_move=1, cancel_effect=None)
                if move_res == 1:
                    blessings[validated_input].consume()
                    moved = True
            else:
                break
            blessings = [b for b in self.player.blessings if not b.is_being_used]
        return moved

