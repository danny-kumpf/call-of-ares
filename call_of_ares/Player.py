import random
from call_of_ares.misc.Reward import Reward
from call_of_ares.dice.WhiteDie import WhiteDie
from call_of_ares.dice.BlueDie import BlueDie
from call_of_ares.dice.RedDie import RedDie
from call_of_ares.tokens.RerollToken import RerollToken
from call_of_ares.tokens.CycleDieToken import CycleDieToken
from call_of_ares.tokens.DieRollPlusOneToken import DieRollPlusOneToken
from call_of_ares.tokens.MovementToken import MovementToken
from call_of_ares.misc.DicePurchasing import PurchaseDice
from call_of_ares.misc.DicePurchasing import PurchaseWhiteDie
from call_of_ares.misc.DicePurchasing import PurchaseBlueDie
from call_of_ares.misc.DicePurchasing import PurchaseRedDie
from call_of_ares.misc.DicePurchasing import PurchaseYellowDie
from call_of_ares.misc.DicePurchasing import PurchaseGreenDie
from call_of_ares.misc.DicePurchasing import PurchasePinkDie
from call_of_ares.misc.DicePurchasing import WhiteIntoBlue
from call_of_ares.misc.DicePurchasing import WhiteIntoRed
from call_of_ares.misc.DicePurchasing import BlueIntoYellow
from call_of_ares.misc.DicePurchasing import RedIntoYellow
from call_of_ares.misc.DicePurchasing import YellowIntoGreen
from call_of_ares.misc.DicePurchasing import GreenIntoPink
from call_of_ares.blessings.GainMoney import GainMoney
from call_of_ares.blessings.TransmuterBlessing import AnyDieAsMove
from call_of_ares.misc.BackAction import BackAction
from call_of_ares.misc.PopUpAction import PopUpAction
from call_of_ares.misc.TargetingInfo import TargetingInfo


class Player:
    def __init__(self, name, ui, master, color, start_zone, index):
        self.NAME = name

        # Game objects
        self.ui = ui
        self.master = master
        self.index = index  # index in master.player_list of this player

        self.color = color
        self.start_zone = start_zone

        # Initialize player's lists of items
        self.heroes = []
        self.dice_bag = []
        self.ready_pool = []
        self.purchase_pool = []
        self.spent_pool = []
        self.die_locs = {
            'READY': self.ready_pool,
            'USED': self.purchase_pool,
            'SPENT': self.spent_pool,
            'BAG': self.dice_bag
        }

        # Add the starting set of dice
        spent_pool = ([WhiteDie(self.master) for i in range(4)]
                      + [BlueDie(self.master) for i in range(1)]
                      + [RedDie(self.master) for i in range(1)])
        for d in spent_pool:
            self.add_die(d)

        self.purchase_dice = PurchaseDice(self)

        # Blessings can give these
        self.upgrade_discount = 0
        self.purchase_discount = 0
        self.purchase_actions = [
            #PurchaseWhiteDie(self),
            PurchaseBlueDie(self),
            WhiteIntoBlue(self),
            WhiteIntoRed(self),
            PurchaseRedDie(self),
            PurchaseYellowDie(self),
            BlueIntoYellow(self),
            RedIntoYellow(self),
            PurchaseGreenDie(self, restricted=True),
            PurchasePinkDie(self, restricted=True),
            YellowIntoGreen(self, restricted=True),
            GreenIntoPink(self)
        ]

        # "misc" actions
        self.back_action = BackAction(self)
        self.accept_action = PopUpAction(self, 'ACCEPT')
        self.fail_action = PopUpAction(self, 'FAIL')
        self.confirm_action = PopUpAction(self, 'CONFIRM')
        self.take_minor_action = PopUpAction(self, 'MINOR')
        self.set_die_actions = [
            PopUpAction(self, '1'),
            PopUpAction(self, '2'),
            PopUpAction(self, '3'),
            PopUpAction(self, '4'),
            PopUpAction(self, '5'),
            PopUpAction(self, '6'),
        ]
        # self.misc_actions = [
        #     self.accept_action, self.fail_action, self.confirm_action
        # ] + self.set_die_actions

        self.tokens = []
        self.add_token(RerollToken, 1)
        self.add_token(DieRollPlusOneToken, 1)
        self.add_token(CycleDieToken, 1)
        self.add_token(MovementToken, 1)
        self.artifacts = []
        self.used_artifacts = []
        self.blessings = []
        self.add_blessing(AnyDieAsMove(self.master))
        self.used_blessings = []

        self.altars = []
        self.used_altars = []
        self.hero_actions = []
        self.major_rewards = []
        self.minor_rewards = []
        self.crowns = []

        # Things can give us functions we'll execute at start/end of turn
        # If we ever need more of these, might need "temp" and "permanent"
        # versions for both these lists
        self.end_turn_functions = []  # these are temporary
        self.start_turn_functions = []  # these are permanent

        # Player counters
        self.victory_points = 0
        self.victory_tokens = 0
        self.death_tokens = 0
        self.successful_hits = 0
        self.money = 0

        # Player bools
        self.is_turn = False
        self.blessing_this_turn = False
        self.in_purchase_phase = False
        self.only_minors = False

        # # ----------------------------- TESTING --------------------------------
        # from call_of_ares.blessings.DicePurchaseDiscount import DicePurchaseDiscount
        # from call_of_ares.blessings.UpgradeDiscount import UpgradeDiscount
        # from call_of_ares.blessings.MoveOne import MoveOne
        # from call_of_ares.blessings.CycleDie import CycleDie
        # from call_of_ares.artifacts.SprintOneHero import SprintOneHero
        # from call_of_ares.artifacts.DrawAndSet import DrawAndSet
        # from call_of_ares.artifacts.GainCycleTokens import GainCycleTokens
        # from call_of_ares.artifacts.GainMixedTokens import RerollAndPlusOne
        # from call_of_ares.artifacts.GainMixedTokens import RerollAndMovement
        # from call_of_ares.artifacts.GainMixedTokens import PlusOneAndMovement
        # from call_of_ares.artifacts.GainMoneyArtifact import GainMoneyArtifact
        # from call_of_ares.artifacts.RainOfFire import RainOfFireArtifact
        # from call_of_ares.blessings.DiceModifiersWithChoices import ModifyYellowGreenPink
        # from call_of_ares.altars.UpgradeAltar import UpgradeAltar
        # from call_of_ares.altars.HealAltar import HealAltar
        # altr = UpgradeAltar(self.master, None)
        # altr.set_player(self)
        # self.altars.append(altr)
        # for i in range(2):
        #     self.add_artifact(SprintOneHero(self.master))
        # for i in range(2):
        #     self.add_artifact(DrawAndSet(self.master))
        # for i in range(1):
        #     self.add_artifact(GainCycleTokens(self.master))
        # self.add_artifact(PlusOneAndMovement(self.master))
        # self.add_artifact(RerollAndPlusOne(self.master))
        # self.add_artifact(RerollAndMovement(self.master))
        # self.add_artifact(GainMoneyArtifact(self.master))
        # self.add_artifact(RainOfFireArtifact(self.master))
        #
        # self.add_blessing(CycleDie(self.master))
        # self.add_blessing(MoveOne(self.master))
        # self.add_blessing(UpgradeDiscount(self.master))
        # # blsg = ModifyYellowGreenPink(self.master)
        # # blsg.set_player(self)
        # # self.blessings.append(blsg)
        # # blsg = ModifyYellowGreenPink(self.master)
        # # blsg.set_player(self)
        # # self.blessings.append(blsg)
        # # self.blessings.append(blsg)
        # # self.blessings.append(blsg)
        # # self.blessings.append(blsg)
        # # self.blessings.append(blsg)
        # # self.blessings.append(blsg)
        #
        # self.add_token(MovementToken, 9)
        # self.add_token(DieRollPlusOneToken, 9)
        # self.add_token(CycleDieToken, 9)
        # self.add_token(RerollToken, 9)
        #
        # # from call_of_ares.dice.YellowDie import YellowDie
        # from call_of_ares.dice.GreenDie import GreenDie
        # from call_of_ares.dice.PinkDie import PinkDie
        # for i in range(6):
        #     self.add_die(PinkDie(self.master))
        # # # for i in range(4):
        # # #     self.add_die(BlueDie(self.master))
        # # for i in range(6):
        # #     self.add_die(GreenDie(self.master))
        # #
        # # #self.victory_tokens = 5
        # # #self.successful_hits = 3
        # # ----------------------------------------------------------------------

    def get_actions(self):
        """
        Return a list of all possible actions this player can take
        :return:
        """
        return (self.ready_pool
                + self.hero_actions
                + self.blessings
                + self.artifacts
                + self.tokens
                + self.altars
                + [self.purchase_dice]
                + self.purchase_actions)

    def get_valid_actions(self, validity_fn):
        """
        Return a list of valid actions this player can take, given a validity
        function to be called for each action
        :param validity_fn:
        :return:
        """
        return [action for action in self.get_actions() if validity_fn(action)]

    def get_valid_heroes(self, validity_fn):
        return [hero for hero in self.heroes if validity_fn(hero)]

    def get_valid_dice(self, validity_fn):
        all_dice = (
            self.ready_pool
            + self.purchase_pool
            + self.spent_pool
            + self.dice_bag
        )
        return [die for die in all_dice if validity_fn(die)]

    def add_hero(self, hero):
        hero.set_player(self)
        self.heroes.append(hero)
        self.hero_actions = self.hero_actions + [
            hero.move,
            hero.search_artifact,
            hero.search_statue,
            hero.search_altar,
            hero.attack,
            hero.minor_power,
            hero.major_power
        ]
        self.ui.display_add_hero(self, hero)

    def refresh_bag(self):
        """
        Move all dice from the spent pool into the bag, and shuffle
        :return:
        """
        while len(self.spent_pool) > 0:
            self.move_die_to(self.spent_pool[0], 'BAG')

    def move_die_to(self, die, mv_to):
        """
        Move a die to this named location, ie 'READY', 'USED', 'SPENT', or 'BAG'
        This is the ONLY way that dice should ever move around. Never just remove
        and append them to things.
        :param die:
        :param mv_to:
        :return:
        """
        mv_from = self.find_die(die)
        if mv_from is None:
            # This die was not in the player's tableu at all. Add it.
            self.add_die(die)
        else:
            self.die_locs[mv_from].remove(die)
            self.die_locs[mv_to].append(die)
            self.ui.display_move_die(die, mv_from, mv_to)

    def draw_dice(self, n):
        """
        Draw n new dice from the bag. Refresh the bag if necessary
        :param n: number of dice to draw
        :return:
            List of the dice that were just drawn
        """
        just_drawn = []
        for d in range(n):
            if len(self.dice_bag) == 0:
                self.refresh_bag()
            if len(self.dice_bag) > 0:
                die = random.choice(self.dice_bag)
                self.move_die_to(die, 'READY')
                just_drawn.append(die)
        self.ui.display_dice_draw(self, just_drawn)
        return just_drawn

    def enter_purchase_phase(self):
        # Use any spend blessings automatically. Dont iterate through
        # self.blessings directly, because that list gets modified as we
        # consume()
        purchasers = [b for b in self.blessings if b.PURCHASER]
        for blessing in purchasers:
            blessing.use()

        # Give re-roll tokens for any unused dice, and fail them.
        while len(self.ready_pool) > 0:
            self.ready_pool[0].consume(0)  # removes itself from list
            self.add_token(RerollToken, 1)

        # Calculate how much money we have. AFTER doing all of the above, or
        # else we'd double count.
        self.money += self.calculate_income()
        self.in_purchase_phase = True
        self.ui.display_discount_and_money(self)

        # Make sure we have some minimum amount of time for shopping
        self.master.timer.add_time_for_shopping()

    def calculate_income(self):
        """
        Calculate how much additional money we would gain, were we to enter the
        Purchase Phase right now.
        :return:
        """
        addl_money = 0

        for blessing in self.blessings:
            if isinstance(blessing, GainMoney):
                addl_money += blessing.get_n_money()

        best_four = []
        for die in (self.purchase_pool + self.ready_pool):
            spend = die.MONEY if die.spend_for is None else die.spend_for
            if len(best_four) < 4:
                best_four.append(spend)
            elif spend > min(best_four):
                # Better than the worse die we included so far
                best_four[best_four.index(min(best_four))] = spend

        addl_money += sum(best_four)
        addl_money += sum([self.master.board.money_for_standing_on(hero.position)
                           for hero in self.heroes if hero.is_alive])

        return addl_money

    def add_die(self, die, loc='SPENT'):
        die.set_player(self)
        self.die_locs[loc].append(die)
        self.ui.display_add_die(self, die, loc)

    def find_die(self, die):
        """
        Return the name of the location where this die is, for this player.
        'READY', 'USED', 'SPENT', 'BAG', or None if not found
        :param die:
        :return:
        """
        for loc in self.die_locs:
            if die in self.die_locs[loc]:
                return loc
        return None

    def remove_die(self, die):
        """
        Find where this die is for this player, and remove it. Delete the die.
        :param die:
        :return:
        """
        # Remove the die from wherever it might be
        loc = self.find_die(die)
        self.die_locs[loc].remove(die)
        self.ui.display_remove_die(self, die, loc)

    def replace_die(self, rmv_die, die_to_add):
        """
        Find rmv_die, wherever it is in the player's inventory, and replace it
        with add_die.
        :param rmv_die:
        :param add_die:
        :return:
        """
        loc = self.find_die(rmv_die)
        self.remove_die(rmv_die)
        self.add_die(die_to_add, loc)

    def add_blessing(self, blessing):
        blessing.set_player(self)
        self.blessings.append(blessing)
        self.ui.display_add_blessing(self, blessing)

    def add_minor_reward(self, reward):
        if not self.master.items_are_hidden_for(self):
            reward.is_hidden = False
        self.minor_rewards.append(reward)
        self.victory_points += reward.points
        self.ui.display_add_reward(self, reward)

    def add_major_reward(self, reward):
        if not self.master.items_are_hidden_for(self):
            reward.is_hidden = False
        self.major_rewards.append(reward)
        self.victory_points += reward.points
        self.ui.display_add_reward(self, reward)

    def add_artifact(self, artifact):
        if not self.master.items_are_hidden_for(self):
            artifact.is_hidden = False
        artifact.set_player(self)
        #artifact.is_restricted = True
        self.artifacts.append(artifact)
        self.master.board.remove(artifact.position, artifact)
        artifact.position = None
        self.ui.display_add_artifact(self, artifact)

    def add_crown(self, crown):
        self.crowns.append(crown)
        if len(self.crowns) > self.master.N_CROWNS_BEFORE_VT:
            self.add_victory_token()
        self.master.board.remove(crown.position, crown)
        crown.position = None
        self.victory_points += crown.points
        self.ui.display_add_crown(self, crown)

    def add_altar(self, altar):
        if altar.NAME == 'MINOR ALTAR' or not self.master.items_are_hidden_for(self):
            altar.is_hidden = False
        if altar.NAME == 'MINOR ALTAR':
            self.add_minor_reward(Reward('MINOR'))
        altar.set_player(self)
        self.altars.append(altar)
        self.master.board.remove(altar.position, altar)
        altar.position = None
        self.ui.display_add_altar(self, altar)

    def add_token(self, TokenClass, n):
        tkn = next((x for x in self.tokens
                    if isinstance(x, TokenClass)), None)
        if tkn is None:
            tkn = TokenClass(self, n)
            self.tokens.append(tkn)
            new_token = True
        else:
            tkn.add_tokens(n)
            new_token = False
        self.ui.display_gain_tokens(self, n, tkn, new_token)

    def hit(self, target):
        """
        Perform a successful hit on the target hero. Only gives any reward
        if it's an enemy hero.
        
        :param target: (Hero)
            Target hero that this player is hitting
        :return:
        """
        target.take_damage()
        
        if target not in self.heroes:
            self.add_successful_hit()
        
            # Handle the reward for this attack
            if not self.blessing_this_turn and not self.only_minors:
                reward = self.master.get_reward()  # prompts user
            else:
                reward = Reward('MINOR')

            if isinstance(reward, Reward):
                self.add_minor_reward(reward)
            else:
                # NOTE: Adding one blessing per turn restriction for now.
                self.blessing_this_turn = True
                self.master.draw_blessing_from_supply(self, reward)

    def add_successful_hit(self):
        self.successful_hits += 1
        self.victory_points += 1  # for the hit token; removed when we cash in
        if self.successful_hits >= 4:
            self.cash_in_hits()
        self.ui.display_add_hit(self)

    def cash_in_hits(self):
        """
        Cash in four hit tokens for a Major Reward, as many times as necessary
        :return:
        """
        while self.successful_hits >= 4:
            self.successful_hits -= 4
            self.victory_points -= 4
            self.add_major_reward(Reward('MAJOR'))
            self.add_victory_token()

    def add_victory_token(self):
        if self.victory_tokens == 0:
            self.allow_greens()
        self.victory_tokens += 1
        self.ui.display_add_victory_token(self)

    def allow_greens(self):
        """
        Un-restrict the actions that allow purchasing of and upgrading into
        green/pink dice
        :return:
        """
        for action in self.purchase_actions:
            action.is_restricted = False

    def start_turn(self):
        """
        Do everything that happens at the start of a turn
        :return:
        """
        # Display the start of this turn
        self.ui.display_turn_start(self)

        # Respawn dead heroes if necessary
        self.spawn_heroes()

        # Make any used blessings available again
        while len(self.used_blessings) > 0:
            self.blessings.append(self.used_blessings.pop(0))
        self.ui.display_all_blessings_usable(self)

        # Reset spend modifiers
        self.purchase_discount = 0
        self.upgrade_discount = 0

        # Allow any artifacts or altars picked up last turn to be used (OSBOLETE)
        for artifact in self.artifacts:
            if artifact.is_restricted:
                artifact.is_restricted = False
        for altar in self.altars:
            if altar.is_restricted:
                altar.is_restricted = False

        # Lift any turn-based restrictions (for Assyrian, Mongol, Centurion)
        for hero in self.heroes:
            hero.moved_this_turn = False
            hero.un_restrict_all()

        # Run any start-turn functions we've been given
        for fn in self.start_turn_functions:
            fn()

        # Reset turn-based info
        self.is_turn = True
        self.blessing_this_turn = False

    def end_turn(self):
        """
        Do everything that happens at the end of a turn
        :return:
        """
        self.in_purchase_phase = False

        # Move purchase pool dice to spent pool
        while len(self.ready_pool) > 0:
            self.ready_pool[0].consume(-1)
        while len(self.purchase_pool) > 0:
            self.purchase_pool[0].consume(-1)

        # Execute any "end of turn" actions we've been given (right now just
        # the DrawAndMove artifact [RETIRED])
        for function_handle in self.end_turn_functions:
            function_handle()
        self.end_turn_functions = []  # clear this

        # Draw a new set of dice (visible right when turn ends)
        self.draw_dice(4)

        # Limit carry-over money
        self.money = min(self.master.MONEY_CARRYOVER, self.money)

        self.is_turn = False

    def spawn_heroes(self):
        """
        Do everything necessary to spawn a hero in one of this player's start
        tiles - or, if they have a MINOR ALTAR attached, adjacent to the heroe's
        death location
        :return:
        """
        for hero in self.heroes:
            if not hero.is_alive:
                self.ui.display_hero_spawn(hero)
                hero.is_alive = True
                hero.health = hero.BASE_HEALTH

                # Get the hero's start location
                targets = [[tile, None] for tile in self.start_zone
                           if hero.move.target_validity(
                               self.master.board.entities[tile])[0]]
                if len(hero.unused_heal_altars) > 0:
                    targets = targets + self.master.board.get_valid_targets(
                        TargetingInfo(hero.respawn_position,
                                      range_list=[0, 1],
                                      target_validity=hero.move.target_validity,
                                      linear=False,
                                      los=False,
                                      wrap=True,
                                      hero=hero)
                    )
                    hero.respawn_position = None
                    altar = hero.unused_heal_altars.pop(0)
                    self.ui.display_spend_heal_altar(hero, altar)
                validated_input = self.ui.prompt_hero_start(
                    targets,
                    hero,
                    cancel_effect='FORCE')
                if validated_input is None:  # turn timed out
                    validated_input = 0
                hero.position = targets[validated_input][0]
                self.master.board.add(targets[validated_input][0], hero)

                # It's safe to automatically set these False, since no action
                # will ever be restricted at the start of a turn... but I'm a
                # little worried.
                # TODO: I was right to be worried way back then, because now,
                #       heroes respawn immediately if they die on your turn. So
                #       In theory, you could kill your own hero to un-restrict
                #       their actions (eg mongol killing herself)
                for action in self.hero_actions:
                    if action.hero is hero:
                        action.is_restricted = False

                self.ui.display_revive_hero(hero)

    def calculate_est_vp(self):
        """
        Calculate the estimated and exact VP of this player, and return all
        sources of VP
        :return:
        """
        crown_pts = sum([c.points for c in self.crowns])
        maj_r_pts = sum([4.5 for r in self.major_rewards])
        min_r_pts = sum([2.5 for r in self.minor_rewards])
        dt_pts = -2*self.death_tokens
        hits_pts = self.successful_hits
        est_vp = crown_pts + maj_r_pts + min_r_pts + dt_pts + hits_pts
        return est_vp, crown_pts, maj_r_pts, min_r_pts, hits_pts, dt_pts

    def calculate_true_vp(self):
        crown_pts = sum([c.points for c in self.crowns])
        maj_r_pts = sum([r.points for r in self.major_rewards])
        min_r_pts = sum([r.points for r in self.minor_rewards])
        dt_pts = -2*self.death_tokens
        hits_pts = self.successful_hits
        true_vp = crown_pts + maj_r_pts + min_r_pts + dt_pts + hits_pts
        return true_vp, crown_pts, maj_r_pts, min_r_pts, hits_pts, dt_pts

    def ends_game(self):
        """
        Check if this player has enough to end the game
        :return:
        """
        return self.victory_tokens >= self.master.VICTORY_TOKENS_TO_END
