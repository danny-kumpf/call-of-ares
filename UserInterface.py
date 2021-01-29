from Board import Board
from heros.Aztec import Aztec
from Player import Player
from Blessing import Blessing
from Reward import Reward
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

    def prompt_target(self, targeting_rules):
        """
        Give the user a list of possible target squares for this action
        :param targeting_rules:
        :return:
        """

        targets = self.master.board.get_valid_targets(targeting_rules)
        if len(targets) > 0:
            print('Available Targets:')
            for idx, target in enumerate(targets):
                entity = self.master.board.entities[target]
                print('    %i: Entity: %s | Position: %s' % (idx, entity, target))
            try:
                target_square = targets[
                    int(input('Select a target square (by number): '))]
            except (ValueError, IndexError):
                target_square = None
        else:
            target_square = None

        return target_square

    def prompt_reward(self):
        """
        Ask the player if they want a blessing or a Minor Reward
        :return:
        """
        print('Choose reward:')
        print('    0: Minor Reward')
        for bdx, blessing in enumerate(self.master.available_blessings):
            print('    %i: %s' % (bdx+1, blessing.text))
        selected = input('Select a reward: ')
        try:
            selected = int(selected)
            if selected == 0:
                reward = Reward('MINOR')
            else:
                reward = self.master.available_blessings.pop(selected-1)
                self.master.refresh_blessings()

        except (ValueError, IndexError):
            reward = Reward('MINOR')

        return reward

    def prompt_spend(self, money):
        """
        """
        print('-- Purchasing Phase --')
        print('Money available: %i' % money)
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
        print('Choose an Action:')
        valid_actions = [a for a in self.master.active_player.actions
                         if validity_fn(a)]
        for idx, c in enumerate(valid_actions):
            print('    %i: %s' % (idx, c.text))
        selected = input('Select a Player Action: ')
        try:
            return valid_actions[int(selected)]
        except (ValueError, IndexError):
            return None

    def prompt_set_die(self, die):
        return int(input('Set %s die to any value: ' % die.NAME))

    def validate_response(self, user_input):
        pass

    def display_turn_start(self):
        print('--- CURRENT PLAYER: %s ---' % self.master.active_player.NAME)

    def display_move(self, hero, origin, destination):
        print('Moved %s from %s to %s' % (hero.NAME, origin, destination))

    def display_attack(self, roll, success, enemy):
        print('Attack roll: %i (%s)' % (roll, 'SUCCESS' if success else 'FAIL'))
        if success:
            print('Hero %s hp: %i -> %i %s'
                  % (enemy.NAME, enemy.health, enemy.health - 1,
                     '' if enemy.health > 1 else '(DEAD)'))

    def display_search(self,  roll, success, item):
        print('Search roll: %i (%s)' % (roll, 'SUCCESS' if success else 'FAIL'))
        if success:
            print('Artifact picked up: %s' % item.text)

    def display_attack_reward(self, reward):
        if isinstance(reward, Reward):
            print('Added %s Reward. Points: %i' % (reward.type, reward.points))
        elif isinstance(reward, Blessing):
            print('Added %s' % reward.text)

    def display_no_targets(self, action):
        print('Could not %s: No valid targets' % action)

    def display_dice_draw(self, player, dice_list):
        print('%s drew the following dice:' % player.NAME)
        for die in dice_list:
            print('    %s' % die.NAME)

    def display_scout_tokens(self, roll, n):
        print('Roll: %i. \n%s received %i Scout Tokens!'
              % (roll, self.master.active_player.NAME, n))



