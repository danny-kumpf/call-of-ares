from call_of_ares.abstract.Blessing import Blessing


class UpgradeDiscount(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Your upgrades cost 1 less'
        self.PHASE = 'NONE'
        self.DISCOUNT = 1
        self.PURCHASER = True

    def _use(self):
        # Note: blessing will never show up because its phase is 'NONE'
        self.player.upgrade_discount += self.DISCOUNT
        self.consume()
