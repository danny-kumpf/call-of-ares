from call_of_ares.abstract.Action import Action
import call_of_ares.dice.WhiteDie as WhiteDie
import call_of_ares.dice.BlueDie as BlueDie
import call_of_ares.dice.RedDie as RedDie
import call_of_ares.dice.YellowDie as YellowDie
import call_of_ares.dice.GreenDie as GreenDie
import call_of_ares.dice.PinkDie as PinkDie
from call_of_ares.graphics.DicePurchaseIcon import DicePurchaseIcon
from call_of_ares.graphics.DiceUpgradeIcon import DiceUpgradeIcon


class PurchaseDice(Action):
    def __init__(self, player):
        super().__init__(player)
        self.NAME = 'ENTER_PURCHASE_PHASE'
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Purchase Dice (ends action phase)'
        self.link_graphic()
        self.allow_cancel = True

    def get_description(self):
        return (
            "Enter the PURCHASE phase.\n\n"
            "Move all dice from READY to USED, and receive one"
            " REROLL token for each die moved this way.\n\n"
            "Convert all INCOME into MONEY\n\n"
            "PURCHASE or UPGRADE as many times as you want\n\n"
            "End turn"
        )

    def _use(self):
        validated_input = (1 if not self.allow_cancel
                           else self.ui.prompt_confirm_permanent_effect(self))

        if validated_input == 1:
            self.player.enter_purchase_phase()
            while self.player.money > 0:
                self.ui.display_purchase_phase(self.player)
                purchase_actions = self.player.get_valid_actions(self.validity_fn)
                validated_input = self.ui.prompt_from_list(
                    purchase_actions,
                    'Available Purchase options:',
                    'Select an option',
                    input_for=self.input_for,
                    to_string=lambda item: item.get_text(),
                    cancel_effect='END TURN'
                )
                if validated_input is not None:
                    purchase_actions[validated_input].use()
                else:
                    # Either the player chose to end, or it timed out
                    break

            self.allow_cancel = True  # resets each turn
            self.player.end_turn()

    def validity_fn(self, action):
        upgradable_condition = True
        if isinstance(action, UpgradeAction):
            valid_dice = self.player.get_valid_dice(action.dice_validity)
            upgradable_condition = len(valid_dice) > 0

        return (action.PHASE == 'PURCHASE_ACTION'
                and not action.is_restricted
                and action.get_cost() <= self.player.money
                and upgradable_condition)

    def link_graphic(self):
        self.graphic = self.master.grm.left_panel[self.player.index].children['store'][0]
        self.graphic.game_obj = self

    def dont_allow_cancel(self):
        self.allow_cancel = False

    @staticmethod
    def input_for(idx, action):
        if hasattr(action, 'dice_validity'):
            # It's an upgrade action
            idx_str = '%s%s' % (action.FROM[0].lower(),
                                action.INTO[0].lower())
        else:
            # It's a purchase action
            idx_str = action.NAME[0].lower()
        return idx_str


class PurchaseAction(Action):
    """
    Abstract base class for all dice purchase actions
    """
    def __init__(self, player, restricted=False):
        super().__init__(player)
        self.PHASE = 'PURCHASE_ACTION'
        self.die_type = None
        self.text = None
        self.NAME = None
        self.COST = None
        self.is_restricted = restricted

    def get_description(self):
        die_description = self.die_type(None).get_description()
        return (
                "COST: $%s\n"
                "\n"
                "Purchase a %s"
                % (self.get_cost(), die_description)
        )

    def _use(self):
        self.player.add_die(self.die_type(self.master), loc='BAG')
        self.player.money -= self.get_cost()

    def get_text(self):
        return '($%i) Purchase a %s die' % (self.get_cost(), self.NAME)

    def get_cost(self):
        return max(0, self.COST - self.player.purchase_discount)

    def link_graphic(self):
        self.graphic = DicePurchaseIcon(self.master.grm, self)
        self.master.grm.add_store_icon(self.graphic)


class PurchaseWhiteDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die_type = WhiteDie.WhiteDie
        self.NAME = 'WHITE'
        self.COST = 0
        self.link_graphic()


class PurchaseBlueDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die_type = BlueDie.BlueDie
        self.NAME = 'BLUE'
        self.COST = 3
        self.link_graphic()


class PurchaseRedDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die_type = RedDie.RedDie
        self.NAME = 'RED'
        self.COST = 3
        self.link_graphic()


class PurchaseYellowDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die_type = YellowDie.YellowDie
        self.NAME = 'YELLOW'
        self.COST = 7
        self.link_graphic()


class PurchaseGreenDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die_type = GreenDie.GreenDie
        self.NAME = 'GREEN'
        self.COST = 11
        self.link_graphic()


class PurchasePinkDie(PurchaseAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.die_type = PinkDie.PinkDie
        self.NAME = 'PINK'
        self.COST = 14
        self.link_graphic()


class UpgradeAction(Action):
    def __init__(self, player, restricted=False):
        super().__init__(player)
        self.text = ''  # not used?
        self.PHASE = 'PURCHASE_ACTION'
        self.is_restricted = restricted

        # Subclasses implement these
        self.FROM = None
        self.INTO = None
        self.NAME = None
        self.COST = None
        self.upgrades_into = None

    def get_description(self):
        return (
            "COST: $%s\n"
            "\n"
            "Choose any %s die you own and UPGRADE it into a %s die "
            % (self.get_cost(), self.FROM, self.INTO)
        )

    def _use(self, apply_cost=True):
        # Pick the die we're upgrading. Could be any of the right color.
        # We're guaranteed to have at least one, if we're being used.
        upgradable = self.player.get_valid_dice(self.dice_validity)
        if len(upgradable) > 1:
            validated_input = self.ui.prompt_from_list(
                upgradable,
                'Upgradable Dice',
                'Choose a die to UPGRADE',
                to_string=lambda die: '(%s) %s' % (self.player.find_die(die),
                                                   die.NAME),
                cancel_effect=None
            )
        else:
            validated_input = 0

        if validated_input is not None:
            if apply_cost:
                self.player.money -= self.get_cost()

            die_to_ug = upgradable[validated_input]

            # Perform the upgrade
            new_die = self.upgrades_into(self.master)
            die_to_ug.copy_mods_onto(new_die)
            self.player.replace_die(die_to_ug, new_die)  # deletes old die

    def get_text(self, disp_cost=True):
        cost_str = '' if not disp_cost else '($%i) ' % self.get_cost()
        return '%sUpgrade %s -> %s' % (cost_str, self.FROM, self.INTO)

    def get_cost(self):
        """
        Sometimes the player may have a permanent upgrade discount, so the cost
        check must be done dynamically
        :return:
        """
        return max(0, self.COST - self.player.upgrade_discount)

    def dice_validity(self, die):
        """
        Am I able to upgrade this die?
        """
        return (die.NAME == self.FROM)
                # and (die in self.player.purchase_pool
                #      or die in self.player.spent_pool))

    def link_graphic(self):
        self.graphic = DiceUpgradeIcon(self.master.grm, self)
        self.master.grm.add_store_icon(self.graphic)


class WhiteIntoBlue(UpgradeAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.FROM = 'WHITE'
        self.INTO = 'BLUE'
        self.NAME = '%s_INTO_%s' % (self.FROM, self.INTO)
        self.COST = 5
        self.upgrades_into = BlueDie.BlueDie
        self.link_graphic()


class WhiteIntoRed(UpgradeAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.FROM = 'WHITE'
        self.INTO = 'RED'
        self.NAME = '%s_INTO_%s' % (self.FROM, self.INTO)
        self.COST = 5
        self.upgrades_into = RedDie.RedDie
        self.link_graphic()


class BlueIntoYellow(UpgradeAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.FROM = 'BLUE'
        self.INTO = 'YELLOW'
        self.NAME = '%s_INTO_%s' % (self.FROM, self.INTO)
        self.COST = 6
        self.upgrades_into = YellowDie.YellowDie
        self.link_graphic()


class RedIntoYellow(UpgradeAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.FROM = 'RED'
        self.INTO = 'YELLOW'
        self.NAME = '%s_INTO_%s' % (self.FROM, self.INTO)
        self.COST = 6
        self.upgrades_into = YellowDie.YellowDie
        self.link_graphic()


class YellowIntoGreen(UpgradeAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.FROM = 'YELLOW'
        self.INTO = 'GREEN'
        self.NAME = '%s_INTO_%s' % (self.FROM, self.INTO)
        self.COST = 7
        self.upgrades_into = GreenDie.GreenDie
        self.link_graphic()


class GreenIntoPink(UpgradeAction):
    def __init__(self, player, restricted=False):
        super().__init__(player, restricted)
        self.FROM = 'GREEN'
        self.INTO = 'PINK'
        self.NAME = '%s_INTO_%s' % (self.FROM, self.INTO)
        self.COST = 4
        self.upgrades_into = PinkDie.PinkDie
        self.link_graphic()
