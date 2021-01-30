from DiceAction import DiceAction
from Reward import Reward
from AbstractHero import AbstractHero
from TargetingInfo import TargetingInfo


class Attack(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.player)
        self.hero = hero
        self.text = '%s: Use this die to ATTACK' % self.hero.NAME

    def use(self, die, target_info=None, required_roll=None):
        """
        Perform a single attack roll, given the input targeting schema and
        required die roll.

        :param target_info:
        :param required_roll:
        :return:
        """

        if target_info is None:
            # Default RED die attack
            target_info = TargetingInfo(self.hero.position, [1],
                                        linear=False,
                                        los=True,
                                        target_type=AbstractHero)
        if required_roll is None:
            required_roll = self.hero.RED

        target = self.ui.prompt_target(target_info)
        if target is None:
            # TODO: maybe user just chose to cancel
            self.ui.display_no_targets('ATTACK')
            return -1

        enemy = self.master.board.entities[target]

        # Perform the roll
        roll = die.get_value()
        success = roll >= required_roll

        self.ui.display_attack(roll, success, enemy)
        if success:
            enemy.take_damage()

            # Handle the reward for this attack
            if not self.player.blessing_this_turn:
                reward = self.ui.prompt_reward()
            else:
                reward = Reward('MINOR')

            if isinstance(reward, Reward):
                self.player.add_minor_reward(reward)
            else:
                self.player.blessing_this_turn = True
                self.player.add_blessing(reward)

            self.ui.display_attack_reward(reward)
        return int(success)

    def get_valid_dice(self):
        return {'RED', 'PINK'}
