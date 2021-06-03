from call_of_ares.abstract.Blessing import Blessing


class DicePurchaseDiscount(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.text = 'Blessing: Your dice purchases cost 1 less'
        self.PHASE = 'NONE'
        self.DISCOUNT = 1
        self.PURCHASER = True
        self.link_graphic('blessing_purchase_discount.png')

    def get_description(self):
        return ('%s\n'
                '\n'
                'Your dice purchases (not upgrades) cost $1 less.'
                % (self.NAME))

    def _use(self):
        # Note: blessing will never show up because its phase is 'NONE'
        self.player.purchase_discount += self.DISCOUNT
        self.consume()
