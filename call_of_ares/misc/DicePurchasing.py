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
        if validated_input != 0:
            self.player.enter_purchase_phase()
            while self.player.money > 0 and self.player.buys > 0:
                self.ui.display_purchase_phase(self.player)
                action = self.master.get_action(self.player,
                                                self.validity_fn,
                                                cancel_effect='END TURN')
                if action is not None:
                    action.use()
                else:
                    break
            self.player.end_turn()

    def validity_fn(self, action):
        return (action.PHASE == 'PURCHASE_ACTION'
                and action.get_cost() <= self.player.money)


class PurchaseAction(Action):
    """
    Abstract base class for all purchase actions
    """
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PURCHASE_ACTION'
        self.die = None
        self.text = None

    def use(self):
        self.player.add_die(copy.copy(self.die))
        self.player.money -= self.die.PURCHASE_COST
        self.player.buys -= 1

    def set_text(self):
        self.text = ('($%i) Purchase a %s die'
                     % (self.die.PURCHASE_COST, self.die.NAME))

    def get_cost(self):
        if self.die is not None:
            return self.die.PURCHASE_COST
        else:
            return self.master.UPGRADE_COST


class PurchaseWhiteDie(PurchaseAction):
    def __init__(self, player):
        super().__init__(player)
        self.die = WhiteDie(None)
        self.set_text()


class PurchaseBlueDie(PurchaseAction):
    def __init__(self, player):
        super().__init__(player)
        self.die = BlueDie(None)
        self.set_text()


class PurchaseRedDie(PurchaseAction):
    def __init__(self, player):
        super().__init__(player)
        self.die = RedDie(None)
        self.set_text()


class PurchaseYellowDie(PurchaseAction):
    def __init__(self, player):
        super().__init__(player)
        self.die = YellowDie(None)
        self.set_text()


class PurchaseGreenDie(PurchaseAction):
    def __init__(self, player):
        super().__init__(player)
        self.die = GreenDie(None)
        self.set_text()


class PurchasePinkDie(PurchaseAction):
    def __init__(self, player):
        super().__init__(player)
        self.die = PinkDie(None)
        self.set_text()


class UpgradeDie(PurchaseAction):
    def __init__(self, player):
        super().__init__(player)
        self.text = '($%i) Upgrade a die' % self.master.UPGRADE_COST

    def use(self):
        die_to_upgrade = self.master.get_die(self.player,
                                             self.validity_fn,
                                             cancel_effect=None)
        if die_to_upgrade is not None:
            new_die = copy.copy(self.master.upgrades[die_to_upgrade.NAME])
            self.player.add_die(new_die)
            self.player.remove_die(die_to_upgrade)
            self.player.money -= self.master.UPGRADE_COST
            self.player.buys -= 1

    def validity_fn(self, die):
        return (
            (die in self.player.purchase_pool_fail
             or die in self.player.purchase_pool_success
             or die in self.player.spent_pool)
            and die.NAME in self.master.upgrades
        )
