from Board import Board
from heros.Aztec import Aztec
from Player import Player
from Blessing import Blessing
from Reward import Reward
from DiceRequest import DiceRequest

class PlayerManager:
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
            dice = [die for die in self.available_dice
                    if self.available_dice[die] > 0]

        # will this be needed? maybe?
        if rules.color is not None:
            dice = [die for die in dice if die == rules.color]

        print('Select Die:')
        for idx, die in enumerate(dice):
            print('    %i: %s' % (idx, die))
        selected = input('Select a die (no selection ends turn): ')
        try:
            return dice[int(selected)]
        except ValueError or IndexError:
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
        self.validate_response()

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

        targets = self.board.get_valid_targets(targeting_rules)
        if len(targets) > 0:
            print('Available Targets:')
            for idx, target in enumerate(targets):
                entity = self.board.entities[target]
                print('    %i: Entity: %s | Position: %s' % (idx, entity, target))
            target_square = targets[
                int(input('Select a target square (by number): '))]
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
        for bdx, blessing in enumerate(self.available_blessings):
            print('    %i: %s' % (bdx+1, blessing.TEXT))
        selected = input('Select a reward: ')
        try:
            selected = int(selected)
            if selected == 0:
                reward = Reward('MINOR')
            else:
                reward = self.available_blessings.pop(selected)
                self.available_blessings.append(Blessing())

        except ValueError or IndexError:
            reward = Reward('MINOR')

        return reward

    def prompt_spend(self):
        """
        """
        money = self.master.active_player.calculate_money()
        print('-- Purchasing Phase --')
        print('Available Dice (price):')
        for idx, die in enumerate(self.available_dice):
            print('    %i: %s ($%i, %i remaining)'
                  % (idx, die, self.prices[die], self.available_dice[die]))
        purchase = input('Select a die to buy: ')

    def prompt_player_action(self):
        print('Choose a Player Action:')
        print('    0: Use a die')
        print('    1: Use a consumable')
        print('    2: Purchase dice (ends turn)')
        selected = input('Select a Player Action: ')
    
    def validate_response(self, user_input):
        pass

    def take_action(self, die, hero):

        # TODO: Figure out how to not hardcode this so much

        print('Using %s die on %s' % (die, hero.NAME))
        if die == 'WHITE':
            targeting_rules = hero.activate_move()
            origin = hero.position
            destination = self.prompt_target(targeting_rules)
            hero.move_to(destination)
            print('Moved %s from %s to %s'
                  % (hero.NAME, origin, destination))
            self.board.update(origin, None)
            self.board.update(destination, hero)
        if die == 'RED':
            targeting_rules = hero.activate_attack()
            target = self.prompt_target(targeting_rules)
            if target is not None:
                already_hit = self.master.active_player.hit_this_turn
                target_hero = self.board.entities[target]
                result = hero.attack(target_hero)
                self.master.active_player.hit_this_turn = already_hit or result
                print('Attack %s' % ('SUCCESS' if result else 'FAIL'))
                print('Hero %s hp remaining: %i'
                      % (target_hero.NAME, target_hero.health))
                if result:
                    # Give the player a reward for the hit
                    if self.master.active_player.hit_this_turn and not already_hit:
                        reward = self.prompt_reward()
                    else:
                        reward = Reward('MINOR')
                    if isinstance(reward, Reward):
                        self.master.active_player.add_minor_reward(reward)
                        print('%s received a Minor Reward'
                              % self.master.active_player.NAME)
                    else:
                        self.master.active_player.add_blessing(reward)
                        print('%s received blessing: %s'
                              % (self.master.active_player.NAME, reward.TEXT))
            else:
                self.master.active_player.drawn.append(die)
                print('Could not use %s die: No targets.' % die)
        if die == 'BLUE':
            targeting_rules = hero.activate_search()
            target = self.prompt_target(targeting_rules)
            if target is not None:
                result = hero.search()
                if result:
                    artifact = self.board.entities[target]
                    print('Search SUCCESS')
                    print('Artifact picked up: %s' % artifact.TEXT)
                    self.master.active_player.add_artifact(artifact)
                    self.board.update(target, None)
                else:
                    print('Search FAIL')
            else:
                self.master.active_player.drawn.append(die)
                print('Could not use %s die: No targets.' % die)

    def check_end(self):
        self.end = False



