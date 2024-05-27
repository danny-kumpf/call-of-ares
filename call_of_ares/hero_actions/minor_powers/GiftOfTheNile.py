from call_of_ares.abstract.MinorPower import MinorPower


class GiftOfTheNile(MinorPower):
    def __init__(self, hero):
        super().__init__(hero)
        self.required_roll = 3
        self.NAME = 'GIFT OF THE NILE'
        self.N_MOVES = 3
        self.text = '%s: Use %s' % (self.hero.NAME, self.NAME)

    def get_description(self):
        return ('(%s) %s\n'
                'Roll: %i\n'
                '\n'
                'Draw a die. Up to %i times, move one of your heroes one tile.'
                % (self.hero.NAME, self.NAME, self.required_roll, self.N_MOVES))

    def _use(self, die):
        """
        Draw a die and place it in your Ready pool. Up to 2 times, you may move
        a hero one space.
        :param die:
        :return:
        """
        roll, result = die.perform_roll(self.roll_type,
                                        self.required_roll,
                                        is_hit=False)
        if result:
            # Draw a die
            dice = self.player.draw_dice(1)
            if len(dice) > 0:
                dice[0].set_is_drawn(True)  # draws always spend for less

            # Up to 3 times, move a hero one space
            for i in range(self.N_MOVES):
                self.ui.display_gift_of_the_nile(i, self.N_MOVES)

                this_res = 0
                hero = None
                while this_res == 0:
                    hero = self.master.get_hero(self.player,
                                                self.hero_validity,
                                                cancel_effect='END')
                    if hero is None:
                        break
                    this_res = hero.move.use(max_move=1, cancel_effect=None)

                if hero is None:
                    break

        return result

    def hero_validity(self, hero):
        return hero.is_alive and not hero.move.is_restricted
