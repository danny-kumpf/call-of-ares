import random
from Reward import Reward
from dice.WhiteDie import WhiteDie
from dice.BlueDie import BlueDie
from dice.RedDie import RedDie
from dice.YellowDie import YellowDie

class Player:
    def __init__(self, name, ui, master):
        self.NAME = name
        self.ui = ui
        self.master = master

        self.heroes = []
        self.victory_points = 0
        self.bag = []
        self.drawn = []
        self.discard = ([WhiteDie(master, ui, self) for i in range(0)]
                        + [BlueDie(master, ui, self) for i in range(3)]
                        + [RedDie(master, ui, self) for i in range(3)]
                        + [YellowDie(master, ui, self) for i in range(3)])
        self.consumables = []
        self.artifacts = []
        self.used_artifacts = []
        self.blessings = []
        self.used_blessings = []
        self.major_rewards = []
        self.minor_rewards = []
        self.crowns = []
        self.death_tokens = 0
        self.successful_hits = 0
        self.is_turn = False
        self.re_rolls = 2
        self.hit_this_turn = False
        self.has_actions = True


        # Players start with their dice out
        self.refresh_bag()
        self.draw_dice(4)

    def add_hero(self, hero):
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
        just_drawn = []
        for d in range(n):
            if len(self.bag) == 0:
                self.refresh_bag()
            die = self.bag.pop(0)
            self.drawn.append(die)
            self.consumables.append(die)
            just_drawn.append(die)

        self.ui.display_dice_draw(self, just_drawn)
        return just_drawn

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
        artifact.player = self
        self.artifacts.append(artifact)
        self.consumables.append(artifact)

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
        while self.successful_hits >= 4:
            self.successful_hits -= 4
            self.add_major_reward(Reward('MAJOR'))

    def start_turn(self):

        # Revive dead heroes if necessary
        dead_heroes = [hero for hero in self.heroes if not hero.is_alive]
        for hero in dead_heroes:
            self.revive_hero(hero)

        # Reset turn-based info
        self.has_actions = True
        self.is_turn = True
        self.hit_this_turn = False

    def end_turn(self):
        if self.successful_hits >= 4:
            self.cash_in_hits()
        while len(self.drawn) > 0:
            self.discard.append(self.drawn.pop(0))
        self.draw_dice(4)
        self.is_turn = False

    def revive_hero(self, hero):
        hero.is_alive = True
        hero.health = hero.BASE_HEALTH
        hero.position = (0, 0, 0)  # TODO, prompt_hero_start

    def ends_game(self):
        """
        Check if this player has enough to end the game
        :return:
        """
        return max(0, len(self.crowns)-3) + len(self.major_rewards) >= 5
