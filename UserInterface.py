from Board import Board
from heros.Aztec import Aztec
from Player import Player
from Blessing import Blessing
from Reward import Reward
from DiceRequest import DiceRequest

class UserInterface:
    def __init__(self, master):
        self.master = master

    def prompt_dice_selection(self, rules):
        """
        Ask the player what die they want to use
        :return:
        """
        dice = []
        if rules.dice is not None:
            dice = rules.dice
        elif rules.source == 'bag':
            dice = [self.master.active_player.bag.pop(0) for idx in range(rules.n)]
        elif rules.source == 'drawn':
            dice = [die for die in self.master.active_player.drawn]
        elif rules.source == 'STORE':
            dice = [die for die in self.master.available_dice
                    if self.master.available_dice[die] > 0]

        # will this be needed? maybe?
        if rules.color is not None:
            dice = [die for die in dice if die == rules.color]

        print('Select Die:')
        for idx, die in enumerate(dice):
            print('    %i: %s' % (idx, die))
        selected = input('Select a die (no selection ends turn): ')
        try:
            return dice[int(selected)]
        except (ValueError, IndexError):
            return None

        # print('Your Dice:')
        # for idx, die in enumerate(self.master.active_player.drawn):
        #     print('    %i: %s' % (idx, die))
        # selected = input('Select a die (no selection ends turn): ')
        # try:
        #     return self.master.active_player.drawn.pop(int(selected))
        # except ValueError or IndexError:
        #     return None

    def prompt_dice_action(self, die):
        """
        Use the die for: standrad usage, wild move, consumable?
        :return:
        """
        print('Do what with %s Die?' % die)
        print('    0: Use Die Normally')
        print('    1: Activate Consumable')
        print('    2: Use as move Die')
        selected = int(input('Select a Die Action: '))
        return selected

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
        :param hero:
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

        except (ValueError, IndexError):
            reward = Reward('MINOR')

        return reward

    def prompt_spend(self):
        """
        """
        money = self.master.active_player.calculate_money()
        print('-- Purchasing Phase --')
        print('Available Dice (price):')
        for idx, die in enumerate(self.master.available_dice):
            print('    %i: %s ($%i, %i remaining)'
                  % (idx, die, self.master.prices[die], self.master.available_dice[die]))
        purchase = input('Select a die to buy: ')

    def prompt_action(self, validity_fn):
        """

        :param satisfies: Function handle. Returns bool. Called on each action.
        :return:
        """
        print('Choose an Action:')
        consumables = [c for c in self.master.active_player.actions
                       if validity_fn(c)]
        for idx, c in enumerate(consumables):
            print('    %i: %s' % (idx, c.text))
        print('    %i: Purchase dice (ends turn)' % len(consumables))
        selected = input('Select a Player Action: ')
        try:
            return consumables[int(selected)]
        except (ValueError, IndexError):
            return None

    def prompt_consumable_selection(self):
        # if len(self.master.active_player.artifacts) == 0:
        #     return None

        print('Your consumables:')
        idx = 0
        for artifact in self.master.active_player.artifacts:
            print('    %i: %s' % (idx, artifact.TEXT))
            idx += 1
        selected = input('Select a Consumable: ')
        try:
            consumable = self.master.active_player.artifacts[int(selected)]
        except (ValueError, IndexError):
            consumable = None
        return consumable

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
            print('Added Blessing: %s' % reward.text)

    def display_no_targets(self, action):
        print('Could not %s: No valid targets' % action)

    def display_dice_draw(self, player, dice_list):
        print('%s drew the following dice:' % player.NAME)
        for die in dice_list:
            print('    %s' % die.NAME)

    def display_scout_tokens(self, roll, n):
        print('Roll: %i. \n%s received %i Scout Tokens!'
              % (roll, self.master.active_player.NAME, n))



