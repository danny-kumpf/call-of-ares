from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.abstract.MinorPower import MinorPower


class Sacrifice(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = [5, 5]
        self.NAME = 'SACRIFICE'
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)
        self.active_die = None

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll: %i/%i\n'
                'Range: 1 (NLR, LOS)\n'
                '\n'
                'Twice, perform an ATTACK. If the roll fails, you may move a'
                ' die from your READY pool to your USED pool to make the roll'
                ' succeed.'
                % (self.hero.NAME, self.NAME, self.required_roll[0],
                   self.required_roll[1]))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [1],
                             self.hero.attack.target_validity,
                             linear=True,
                             los=True,
                             wrap=False)

    def _use(self, die):
        self.active_die = die
        result = 0
        for i in range(len(self.required_roll)):
            cancel_effect = None if i == 0 else 'END'
            target_info = self.get_target_info()
            self.ui.display_range(target_info, targeting=True)
            this_res = self.hero.attack.use(die,
                                            target_info=target_info,
                                            required_roll=self.required_roll[i],
                                            roll_type=self.roll_type,
                                            cancel_effect=cancel_effect)
            if this_res == -1:
                if i == 0:
                    # first attack was canceled
                    result = -1
                break
            elif this_res == 0:
                # The player may sacrifice a die to make the attack hit
                self.ui.display_sacrifice_fail()
                sacable = [d for d in self.player.ready_pool
                           if d is not self.active_die]
                validated_input = self.ui.prompt_from_list(
                    sacable,
                    'Dice to SACRIFICE:',
                    'Choose a die to SACRIFICE (or any other input to continue)',
                    cancel_effect='CONT',
                    discard=True
                )
                if validated_input is not None:
                    # Hit the hero
                    self.player.hit(self.hero.attack.last_hero_targeted)

                    # Discard the die into success pool
                    sacable[validated_input].consume(1)

                    # Attack was successful
                    this_res = 1

            result = int(result or this_res)

        return result

    def validity_fn(self, die):
        return die in self.player.ready_pool and die is not self.active_die

