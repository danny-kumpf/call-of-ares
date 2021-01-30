import random
from Reward import Reward
from AbstractDie import AbstractDie
from dice.WhiteDie import WhiteDie
from dice.BlueDie import BlueDie
from dice.RedDie import RedDie
from dice.YellowDie import YellowDie
from dice.GreenDie import GreenDie
from dice.PinkDie import PinkDie
from RerollToken import RerollToken
from PurchaseDice import PurchaseDice
from blessings.ModifyMinorPowerRoll import ModifyMinorPowerRoll
from blessings.RedAsMinorPower import RedAsMinorPower

class Player:
    def __init__(self, name, ui, master):
        self.NAME = name
        self.ui = ui
        self.master = master

        self.heroes = []
        self.victory_points = 0
        self.bag = []
        self.discard = ([WhiteDie(self) for i in range(0)]
                        + [BlueDie(self) for i in range(1)]
                        + [RedDie(self) for i in range(2)]
                        + [YellowDie(self) for i in range(1)]
                        + [GreenDie(self) for i in range(1)]
                        + [PinkDie(self) for i in range(0)])
        self.actions = [
            PurchaseDice(self),
            RerollToken(self, 2),
            ModifyMinorPowerRoll(self),
            RedAsMinorPower(self)
        ]
        self.artifacts = []
        self.used_artifacts = []
        self.blessings = []
        self.used_blessings = []
        self.major_rewards = []
        self.minor_rewards = []
        self.crowns = []
        self.purchase_pool_fail = []
        self.purchase_pool_success = []
        self.death_tokens = 0
        self.successful_hits = 0
        self.is_turn = False
        self.re_rolls = 2
        self.blessing_this_turn = False
        self.has_actions = True
        self.used_wild_move = False

        # Players start with their dice out
        self.refresh_bag()
        self.draw_dice(4)

    def add_hero(self, hero):
        self.heroes.append(hero)
        self.actions = self.actions + [
            hero.move,
            hero.search,
            hero.attack,
            hero.minor_power,
            hero.major_power
        ]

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
            self.actions.append(die)
            just_drawn.append(die)

        self.ui.display_dice_draw(self, just_drawn)
        return just_drawn

    def calculate_money(self):

        # We're in the purchase phase. Fail any dice remaining.
        dice = [item for item in self.actions if isinstance(item, AbstractDie)]
        for die in dice:
            die.consume(0)

        money = sum([die.FAIL_MONEY for die in self.purchase_pool_fail])
        money += sum([die.SUCCESS_MONEY for die in self.purchase_pool_success])
        # TODO: Influence tokens
        return money

    def add_die(self, die):
        die.set_player(self)
        self.discard.append(die)

    def add_blessing(self, blessing):
        blessing.set_player(self)
        self.actions.append(blessing)

    def add_minor_reward(self, reward):
        self.minor_rewards.append(reward)
        self.victory_points += reward.points

    def add_major_reward(self, reward):
        self.major_rewards.append(reward)
        self.victory_points += reward.points

    def add_artifact(self, artifact):
        artifact.set_player(self)
        self.artifacts.append(artifact)
        self.actions.append(artifact)
        self.ui.display_add_artifact(self, artifact)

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

        # Make any used blessings available
        self.actions = self.actions + self.used_blessings
        self.used_blessings = []

        # Reset turn-based info
        self.used_wild_move = False
        self.has_actions = True
        self.is_turn = True
        self.blessing_this_turn = False

    def end_turn(self):

        # Cash in hits for Major Rewards, if applicable
        self.cash_in_hits()

        # Move purchase pool dice to discard
        while len(self.purchase_pool_fail) > 0:
            self.discard.append(self.purchase_pool_fail.pop(0))
        while len(self.purchase_pool_success) > 0:
            self.discard.append(self.purchase_pool_success.pop(0))

        # Draw a new set of dice (visible right when turn ends)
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
