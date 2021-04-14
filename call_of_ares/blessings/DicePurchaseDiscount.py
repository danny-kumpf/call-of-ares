from call_of_ares.abstract.Blessing import Blessing


class DicePurchaseDiscount(Blessing):
    def __init__(self, master):
        super().__init__(master)
        self.text = 'Blessing: Your dice purchases cost 1 less'
        self.PHASE = 'NONE'
        self.DISCOUNT = 1
        self.PERMANENT = True

    def use(self):
        # Note: We don't consume this blessing, but it will never show up in the
        # action selection because its phase is 'NONE'
        self.player.purchase_discount += self.DISCOUNT
