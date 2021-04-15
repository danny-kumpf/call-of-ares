from call_of_ares.abstract.Action import Action
import call_of_ares.dice.WhiteDie as WhiteDie
import call_of_ares.dice.BlueDie as BlueDie
import call_of_ares.dice.RedDie as RedDie
import call_of_ares.dice.YellowDie as YellowDie
import call_of_ares.dice.GreenDie as GreenDie
import call_of_ares.dice.PinkDie as PinkDie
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
        self.player.add_die(copy.deepcopy(self.die))
        self.player.money -= self.get_cost()

    def get_text(self):
        return '($%i) Purchase a %s die' % (self.get_cost(), self.die.NAME)

    def get_cost(self):
        if self.die is not None:
            return max(0, self.die.PURCHASE_COST - self.player.purchase_discount)
        else:
            return None


class PurchaseWhiteDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = WhiteDie.WhiteDie(None)
        self.NAME = self.die.NAME


class PurchaseBlueDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = BlueDie.BlueDie(None)
        self.NAME = self.die.NAME


class PurchaseRedDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = RedDie.RedDie(None)
        self.NAME = self.die.NAME


class PurchaseYellowDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = YellowDie.YellowDie(None)
        self.NAME = self.die.NAME


class PurchaseGreenDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = GreenDie.GreenDie(None)
        self.NAME = self.die.NAME


class PurchasePinkDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die = PinkDie.PinkDie(None)
        self.NAME = self.die.NAME


class UpgradeDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.text = 'Upgrade a die'
        self.NAME = 'UPGRADE'

    def get_text(self):
        return self.text

    def use(self):
        """
        Open the "dice upgrade" selection screen and allow the user to upgrade
        a die.
        :return:
        """
        dice = self.player.get_valid_dice(self.dice_validity)
        upgrade_actions = []
        for die in dice:
            for ug in die.upgrades:
                if self.upgrade_validity(ug):
                    upgrade_actions.append(ug)

        if len(upgrade_actions) == 0:
            upgrade = None
        else:
            validated_input = self.ui.prompt_upgrade(upgrade_actions,
                                                     cancel_effect=None)
            upgrade = (None if validated_input is None
                       else upgrade_actions[validated_input])

        if upgrade is not None:
            upgrade.use()

    def dice_validity(self, die):
        return (
            die in self.player.purchase_pool
            or die in self.player.spent_pool
        )

    def upgrade_validity(self, upgrade):
        return (
            upgrade.get_cost() <= self.player.money
            and not upgrade.is_restricted
        )


# TODO: make this a subclass of Action? Set the player/master/ui when the die's are set?
class UpgradeAction:
    def __init__(self, die, restricted=False):
        self.text = 'Upgrade a die'  # not used?
        self.NAME = 'UPGRADE'       # not used?
        self.die = die
        self.is_restricted = restricted

        # Subclasses implement these
        self.COST = None
        self.upgrades_into = None

    def use(self, apply_cost=True):
        if apply_cost:
            self.die.player.money -= self.get_cost()
        new_die = copy.deepcopy(self.upgrades_into)
        self.die.copy_mods_onto(new_die)
        self.die.player.replace_die(self.die, new_die)  # deletes old die
        del self  # goodbye cruel world

    def get_text(self, disp_cost=True):
        cost_str = '' if not disp_cost else '($%i) ' % self.get_cost()
        return '%s%s -> %s' % (cost_str, self.die.NAME, self.upgrades_into.NAME)

    def get_cost(self):
        """
        Sometimes the player may have a permanent upgrade discount, so the cost
        check must be done dynamically
        :return:
        """
        return max(0, self.COST - self.die.player.upgrade_discount)


class WhiteIntoBlue(UpgradeAction):
    def __init__(self, die, restricted=False):
        super().__init__(die, restricted)
        self.die = die
        self.COST = 4
        self.upgrades_into = BlueDie.BlueDie(None)


class WhiteIntoRed(UpgradeAction):
    def __init__(self, die, restricted=False):
        super().__init__(die, restricted)
        self.die = die
        self.COST = 3
        self.upgrades_into = RedDie.RedDie(None)


class BlueIntoYellow(UpgradeAction):
    def __init__(self, die, restricted=False):
        super().__init__(die, restricted)
        self.die = die
        self.COST = 5
        self.upgrades_into = YellowDie.YellowDie(None)


class RedIntoYellow(UpgradeAction):
    def __init__(self, die, restricted=False):
        super().__init__(die, restricted)
        self.die = die
        self.COST = 5
        self.upgrades_into = YellowDie.YellowDie(None)


class YellowIntoGreen(UpgradeAction):
    def __init__(self, die, restricted=False):
        super().__init__(die, restricted)
        self.die = die
        self.COST = 5
        self.upgrades_into = GreenDie.GreenDie(None)


class GreenIntoPink(UpgradeAction):
    def __init__(self, die, restricted=False):
        super().__init__(die, restricted)
        self.die = die
        self.COST = 3
        self.upgrades_into = PinkDie.PinkDie(None)
