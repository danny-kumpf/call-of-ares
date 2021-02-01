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

    def prompt_target(self, targets, cancel_effect=None):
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
                if cancel_effect is not None:
                    selected = self.prompt_consequential_cancel(cancel_effect)
                    if selected == '0':
                        # Invalid selection, cancelling has an effect, and user
                        # wants to re-do it
                        target = self.prompt_target(targets, cancel_effect)
                    else:
                        # Invalid selection, cancelling has an effect, but the
                        # user is OK with that
                        target = (None, None)
                else:
                    # Invalid selection, but no effect of cancelling
                    target = (None, None)
        else:
            # Prompted for targets, but there were none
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

    def prompt_action(self, validity_fn, cancel_effect=None):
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
            raw_input = input('Select an Action: ')
            validated_input = self.validate_response(
                raw_input,
                range(len(valid_actions)),
                cancel_effect,
                self.prompt_action,
                validity_fn
            )
        else:
            validated_input = None
        return validated_input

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

    def prompt_consequential_cancel(self, effect):
        print('Invalid selection. Action will be cancelled.')
        print('Cancelling this action will cause it to %s.'
              ' Do you want to cancel?' % effect)
        print('    0: No, bring me back to the action selection')
        print('    1: Yes, cancel it (any other selection defaults to "yes")')
        return input('Cancel?:')

    def validate_response(self, user_input, valid_inputs, cancel_effect=None,
                          calling_fn=None, *args):
        """
        Take the raw user input and return the final input to be used by the
        prompt function that called this.
        :param valid_inputs:
        :param user_input:
        :param cancel_effect:
        :return:
        """

        try:
            assert(int(user_input) in valid_inputs)
            validated_input = int(user_input)
        except (ValueError, AssertionError):
            if cancel_effect is not None:
                selected = self.prompt_consequential_cancel(cancel_effect)
                if selected == '0':
                    # Invalid selection, cancelling has an effect, and user
                    # wants to re-do it
                    validated_input = calling_fn(*args)
                else:
                    # Invalid selection, cancelling has an effect, but the
                    # user is OK with that
                    validated_input = None
            else:
                # Invalid selection, but no effect of cancelling
                validated_input = None
        return validated_input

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

