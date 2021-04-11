from call_of_ares.abstract.Action import Action
from call_of_ares.dice.WhiteDie import WhiteDie
from call_of_ares.dice.BlueDie import BlueDie
from call_of_ares.dice.RedDie import RedDie
from call_of_ares.dice.YellowDie import YellowDie
from call_of_ares.dice.GreenDie import GreenDie
from call_of_ares.dice.PinkDie import PinkDie
import copy


class PurchaseDice(Action):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Purchase Dice (ends turn)'

    def use(self):
        validated_input = self.ui.prompt_confirm_permanent_effect(self)
        if validated_input == 1:
            self.player.enter_purchase_phase()
            while self.player.money > 0:
                self.ui.display_purchase_phase(self.player)
                purchase_actions = self.player.get_valid_actions(self.validity_fn)
                validated_input = self.ui.prompt_purchase(purchase_actions,
                                                          cancel_effect='END TURN')
                if validated_input is not None:
                    purchase_actions[validated_input].use()
                else:
                    break

            self.player.end_turn()

    def validity_fn(self, action):
        return (action.PHASE == 'PURCHASE_ACTION'
                and not action.is_restricted
                and (action.get_cost() is None
                     or action.get_cost() <= self.player.money))


class PurchaseAction(Action):
    """
    Abstract base class for all purchase actions
    """
    def __init__(self, player, restricted=False):
        super().__init__(player)
        self.PHASE = 'PURCHASE_ACTION'
        self.die = None
        self.text = None
        self.NAME = None
        self.is_restricted = restricted

    def use(self):
        self.player.add_die(copy.copy(self.die))
        self.player.money -= self.die.PURCHASE_COST

    def set_text(self):
        self.text = ('($%i) Purchase a %s die'
                     % (self.die.PURCHASE_COST, self.die.NAME))
        self.NAME = self.die.NAME

    def get_cost(self):
        if self.die is not None:
            return self.die.PURCHASE_COST
        else:
            return None


class PurchaseWhiteDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = WhiteDie(None)
        self.set_text()


class PurchaseBlueDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = BlueDie(None)
        self.set_text()


class PurchaseRedDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = RedDie(None)
        self.set_text()


class PurchaseYellowDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = YellowDie(None)
        self.set_text()


class PurchaseGreenDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = GreenDie(None)
        self.set_text()


class PurchasePinkDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = PinkDie(None)
        self.set_text()


class UpgradeDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.text = 'Upgrade a die'
        self.NAME = 'UPGRADE'

    def use(self):
        die_to_upgrade = self.master.get_die(self.player,
                                             self.validity_fn,
                                             upgrade=True,
                                             cancel_effect=None)
        if die_to_upgrade is not None:
            self.player.money -= die_to_upgrade.UPGRADE_COST
            new_die = copy.copy(self.master.upgrades[die_to_upgrade.NAME])
            self.player.add_die(new_die)
            self.player.remove_die(die_to_upgrade)  # deletes old die

    def get_restricted_upgrades(self):
        if self.master.round == 1:
            return {'YELLOW'}
        else:
            return set()

    def validity_fn(self, die):
        return (
            (die in self.player.purchase_pool
             or die in self.player.purchase_pool_zero
             or die in self.player.spent_pool)
            and die.NAME in self.master.upgrades
            and die.NAME not in self.get_restricted_upgrades()
            and die.UPGRADE_COST <= self.player.money
        )

# class WhiteIntoBlue(UpgradeAction):
#     def __init__(self, player, restricted=False):
#         super().__init__(player, restricted)
#         self.die = BlueDie(None)
#         self.set_text()
#         self.requires = WhiteDie