from call_of_ares.abstract.Blessing import Blessing


class UpgradeDiscount(Blessing):
    def __init__(self, player):
        super().__init__(player)
        self.PHASE = 'NONE'
        self.DISCOUNT = 1
        self.PURCHASER = True
        self.link_graphic('blessing_upgrade_discount.png')
        self.text = 'Blessing: Your dice upgrades cost %i less' % self.DISCOUNT

    def get_description(self):
        return ('%s\n'
                '\n'
                'Your dice upgrades (not purchases) cost $%i less this turn'
                ' (used automatically at end of turn).'
                % (self.NAME, self.DISCOUNT))

    def _use(self):
        # Note: blessing will never show up because its phase is 'NONE'
        self.player.upgrade_discount += self.DISCOUNT
        self.consume()
