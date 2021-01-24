import random
from Reward import Reward

class Player:
    def __init__(self, name):
        self.NAME = name
        self.heroes = []
        self.victory_points = 0
        self.bag = []
        self.drawn = []
        self.discard = ['WHITE']*3 + ['BLUE']*2 + ['RED']*5
        self.artifacts = []
        self.used_artifacts = []
        self.blessings = []
        self.used_blessings = []
        self.major_rewards = []
        self.minor_rewards = []
        self.crowns = []
        self.successful_hits = 0
        self.is_turn = False
        self.re_rolls = 2
        self.hit_this_turn = False

        # Players start with their dice out
        self.refresh_bag()
        self.draw_dice(4)

    def add_hero(self, hero):
        hero.player = self
        self.heroes.append(hero)
        #self.heroes[name] = hero

    def refresh_bag(self):
        """
        Move the dice from the discard back into the bag, and shuffle
        :return:
        """
        self.bag = [die for die in self.discard]
        self.discard = []
        random.shuffle(self.bag)

    def draw_dice(self, n):
        """
        Draw n new dice from the bag
        :param n: number of dice to draw
        :return:
        """
        for d in range(n):
            if len(self.bag) == 0:
                self.refresh_bag()
            self.drawn.append(self.bag.pop(0))

    def calculate_money(self):
        return 0

    def buy_die(self, die):
        pass

    def add_blessing(self, blessing):
        pass

    def add_minor_reward(self, reward):
        self.minor_rewards.append(reward)
        self.victory_points += reward.points

    def add_major_reward(self, reward):
        self.major_rewards.append(reward)
        self.victory_points += reward.points

    def add_artifact(self, artifact):
        self.artifacts.append(artifact)

    def activate_artifact(self, artifact):
        artifact.use()
        self.used_artifacts.append(artifact)
        # TODO: remove from artifacts

    def use_artifact(self, artifact):
        pass

    def add_crown(self, crown):
        self.crowns.append(crown)
        self.victory_points += crown.points

    def cash_in_hits(self):
        """
        Cash in four hit tokens for a Major Reward
        :return:
        """
        self.successful_hits = 0
        self.add_major_reward(Reward('MAJOR'))

    def start_turn(self):
        self.is_turn = True
        self.hit_this_turn = False

    def end_turn(self):
        while len(self.drawn) > 0:
            self.discard.append(self.drawn.pop(0))
        self.draw_dice(4)
        self.is_turn = False

    def ends_game(self):
        """
        Check if this player has enough to end the game
        :return:
        """
        return len(self.crowns) >= 5 or len(self.major_rewards) >= 5
