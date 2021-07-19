from call_of_ares.abstract.DiceAction import DiceAction
import call_of_ares.abstract.Hero as Hero  # note: circular import
from call_of_ares.misc.TargetingInfo import TargetingInfo


class Attack(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.master)
        self.NAME = 'ATTACK'
        self.hero = hero
        self.text = '%s: ATTACK' % self.hero.NAME
        self.last_hero_targeted = None
        self.roll_type = 'ATTACK'

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll:  %i\n'
                'Range:  1 (NLR, LoS)\n'
                '\n'
                'HIT an enemy hero.'
                % (self.hero.NAME, self.NAME, self.hero.RED))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [1],
                             self.target_validity,
                             linear=False,
                             los=True,
                             wrap=False)

    def _use(self, die, target_info=None, required_roll=None, roll_type=None,
            cancel_effect=None, target_hero=None, allow_fail=False, allow_mods=None):
        """
        Perform a single attack roll, given the input targeting schema and
        required die roll for success.

        :param target_info:
        :param required_roll (int):
            The roll value must be greater than or equal to this value in order
            to successfully hit
        :param roll_type (str):
            What type of action we're rolling this Attack for. Could be
            'ATTACK', 'MINOR_POWER', 'MAJOR_POWER', 'ARTIFACT' (flipper might get its own use()...)
        :return:
        """
        if target_info is None:
            # Default RED die attack
            target_info = self.get_target_info()

        if required_roll is None:
            required_roll = self.hero.RED

        if roll_type is None:
            roll_type = self.roll_type

        if target_hero is None:
            self.ui.display_range(target_info, targeting=True)
            tile, target_hero = self.master.get_target(target_info,
                                                       cancel_effect)

        if target_hero is None:
            # User cancelled this particular attack
            result = -1
        else:
            # Perform the roll and hit if successful
            if allow_mods is None:
                allow_mods = target_hero in self.player.heroes
            roll, result = die.perform_roll(roll_type,
                                            required_roll,
                                            allow_fail=allow_fail,
                                            allow_mods=allow_mods)
            if result == 1:
                self.player.hit(target_hero)

            self.last_hero_targeted = target_hero  # just for Sacrifice
        return result

    def target_validity(self, entities):
        """
        This function gets called on each board tile's contents to determine
        whether that tile is a valid target for this action.
        :param entities:
            board.entities[tile] for some tile
        :return:
            bool (tile has valid target)
            Hero (a hero, if such a thing exists, or None)
        """
        hero = next((item for item in entities
                    if (isinstance(item, Hero.Hero)
                        and item not in self.player.heroes)), None)
        valid = hero is not None
        return valid, hero


