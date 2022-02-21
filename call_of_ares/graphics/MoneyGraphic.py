from call_of_ares.graphics.generic.BoxWithText import BoxWithText


class MoneyGraphic(BoxWithText):
    def __init__(self, master, player_idx):
        super().__init__(
            size=(60, 35),
            color=(255, 216, 0),
            text='0',
            text_clr=(0, 0, 0),
            text_sz=25
        )
        self.game_obj = MoneyDescriptionDisplayer(master, player_idx)


# This class only exists because on_hover expects the *game_obj* to have the
# get_description member, not the *graphical* obj. A bit hacky, since the
# money display has no game object.
class MoneyDescriptionDisplayer:
    def __init__(self, master, player_idx):
        self.master = master
        self.player_idx = player_idx

    def get_description(self):
        if len(self.master.player_list) <= self.player_idx:
            return None

        player = self.master.player_list[self.player_idx]
        if player.in_purchase_phase:
            income_str = ''
        else:
            income_str = ("Expected INCOME:  $%i\n"
                          "\n"
                          "(INCOME is added to MONEY at the beginning of the"
                          " PURCHASE phase)"
                          % player.calculate_income())
        return (
            "MONEY available:  $%i\n"
            "\n"
            "%s"
            % (player.money, income_str)
        )