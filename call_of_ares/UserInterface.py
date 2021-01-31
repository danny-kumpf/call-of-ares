from call_of_ares.misc.Reward import Reward
import copy

class UserInterface:
    def __init__(self, master):
        self.master = master

    def prompt_hero(self):
        """
        Ask the player what hero they want to use
        :return:
        """
        print('Your Heroes:')
        for idx, hero in enumerate(self.master.active_player.heroes):
            print('    %i: %s' % (idx, hero.NAME))
        return self.master.active_player.heroes[
            int(input('Select a Hero (by number): '))]

    def prompt_target(self, targets):
        """
        Give the user a list of possible target squares for this action
        :param targets:
        :return: (2-tuple of object or None)
            First element is the selected target's position. Second is the target
            object itself
        """

        if len(targets) > 0:
            print('Available Targets:')
            for idx, target in enumerate(targets):
                print('    %i: Entity: %s | Position: %s' % (idx, target[1], target[0]))
            selected = input('Select a target: ')
            try:
                target = targets[int(selected)]
            except (ValueError, IndexError):
                target = (None, None)
        else:
            target = (None, None)

        return target

    def prompt_reward(self):
        """
        Ask the player if they want a blessing or a Minor Reward
        :return:
        """
        print('Available Rewards:')
        print('    0: Minor Reward')
        for bdx, blessing in enumerate(self.master.available_blessings):
            print('    %i: %s' % (bdx+1, blessing.text))
        selected = input('Select a reward: ')
        try:
            selected = int(selected)
            if selected == 0:
                reward = Reward('MINOR')
            else:
                reward = self.master.available_blessings[selected-1]
        except (ValueError, IndexError):
            reward = Reward('MINOR')

        return reward

    def prompt_spend(self, money, buys):
        """
        """
        print('-- Purchasing Phase --')
        print('Money available: %i (%i buys remaining)' % (money, buys))
        print('Available Dice:')
        for idx, die in enumerate(self.master.dice_store):
            print('    %i: %s ($%i, %i remaining)'
                  % (idx, die.NAME, die.PURCHASE_COST,
                     self.master.num_dice_left[die.NAME]))
        purchase = input('Select a die to buy: ')
        try:
            die = copy.copy(self.master.dice_store[int(purchase)])
        except (ValueError, IndexError):
            die = None
        return die

    def prompt_action(self, validity_fn):
        """

        :param validity_fn: Function handle. Returns bool. Called on each action.
        :return:
        """
        valid_actions = [a for a in self.master.active_player.get_actions()
                         if validity_fn(a)]
        if len(valid_actions) > 0:
            print('Available Actions:')
            for idx, c in enumerate(valid_actions):
                print('    %i: %s' % (idx, c.text))
            selected = input('Select an Action: ')
            try:
                return valid_actions[int(selected)]
            except (ValueError, IndexError):
                return None
        else:
            return None

    def prompt_set_die(self, die):
        return int(input('Set %s die to any value: ' % die.NAME))

    def prompt_blessing_choice(self, choices):
        print('Choose an Action:')
        for idx in choices:
            print('    %i: %s' % (idx, choices[idx]))
        selected = input('Select a Player Action: ')
        try:
            return int(selected)
        except ValueError:
            return None

    def prompt_non_thresholded_roll(self, roll, roll_type):
        print('%s roll: %i. Accept?' % (roll_type, roll))
        print('    0: Accept die')
        print('    1: FAIL die (allows use of blessings/tokens)')
        selected = input('Accept or FAIL roll: ')
        if selected == '1':
            return False
        else:
            return True

    def validate_response(self, user_input):
        pass

    def display_add_die(self, player, die):
        print('%s received a %s die!' % (player.NAME, die.NAME))

    def display_turn_start(self):
        print('--- CURRENT PLAYER: %s ---' % self.master.active_player.NAME)

    def display_move(self, hero, origin, destination):
        print('Moved %s from %s to %s' % (hero.NAME, origin, destination))

    def display_roll(self, die, roll_type, success):
        if die.modifier > 0:
            modifier_str = ' (+%i)' % die.modifier
            value_str = '%i' % (die.value - 1)
        else:
            modifier_str = ''
            value_str = '%i' % die.value
        success_str = 'SUCCESS' if success else 'FAIL'
        print('%s roll: %s%s (%s)'
              % (roll_type, value_str, modifier_str, success_str))

    def display_take_damage(self, hero):
        print('Hero %s was hit! Health remaining: %i -> %i'
              % (hero.NAME, hero.health+1, hero.health))

    def display_heal(self, hero, orig_hp):
        print('Hero %s was healed! Health remaining: %i -> %i'
              % (hero.NAME, orig_hp, hero.health))

    def display_hero_death(self, hero):
        print('Hero killed: %s' % hero.NAME)

    def display_add_artifact(self, player, artifact):
        print('%s picked up Artifact: %s' % (player.NAME, artifact.text))

    def display_no_targets(self, action):
        print('Could not %s: No valid targets' % action)

    def display_dice_draw(self, player, dice_list):
        print('%s drew the following dice:' % player.NAME)
        for die in dice_list:
            print('    %s' % die.NAME)

    def display_movement_tokens(self, player, n):
        print('%s received %i Movement Tokens!' % (player.NAME, n))

    def display_available_blessings(self):
        print('Available Blessings:')
        for blessing in self.master.available_blessings:
            print('%s' % blessing.text)

    def display_add_blessing(self, player, blessing):
        print('%s received %s' % (player.NAME, blessing.text))

    def display_add_reward(self, player, reward):
        print('%s received a %s Reward! Points: %i'
              % (player.NAME, reward.type, reward.points))

    def display_add_crown(self, player, crown):
        print('%s received a Crown! Points: %i' % (player.NAME, crown.points))

    def display_add_altar(self, player, altar):
        print('%s received %s' % (player.NAME, altar.text))

