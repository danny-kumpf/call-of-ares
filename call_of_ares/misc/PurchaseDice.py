from call_of_ares.abstract.Action import Action


class PurchaseDice(Action):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'PLAYER_ACTION'
        self.text = 'Purchase Dice (ends turn)'

    def use(self):
        money = self.player.calculate_money()
        buys = 2
        while money > 0 and buys > 0:
            die = self.master.get_bought_die(money, buys)
            if die is not None:
                self.player.add_die(die)
                money -= die.PURCHASE_COST
                buys -= 1
            else:
                break
        self.player.end_turn()
