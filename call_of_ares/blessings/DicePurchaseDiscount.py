from call_of_ares.abstract.Blessing import Blessing


class DicePurchaseDiscount(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'NONE'
        self.DISCOUNT = 2
        self.PURCHASER = True
        self.link_graphic('blessing_purchase_discount.png')
        self.text = 'Blessing: Your dice purchases cost %i less' % self.DISCOUNT

    def get_description(self):
        return ('%s\n'
                '\n'
                'Your dice purchases (not upgrades) cost $%i less this turn'
                ' (used automatically at end of turn).'
                % (self.NAME, self.DISCOUNT))

    def _use(self):
        # Note: blessing will never show up because its phase is 'NONE'
        self.player.purchase_discount += self.DISCOUNT
        self.consume()
