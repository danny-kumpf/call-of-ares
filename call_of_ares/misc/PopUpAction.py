from call_of_ares.abstract.Action import Action
from call_of_ares.graphics.BoxWithText import BoxWithText


class PopUpAction(Action):
    """
    This class lets you put options in the "MISC" box, eg for Fortitude
    """
    def __init__(self, player, name, master=None):
        super().__init__(player, master=master)
        self.NAME = name
        self.text = name
        self.link_grpahic()

    def get_text(self):
        return self.text

    def use(self):
        return -1  # dont think these ever get used? they're just for graphics

    def link_grpahic(self):
        self.graphic = BoxWithText(
            self.master.grm,
            size=(80, 65),
            color=(150, 150, 150),
            text=self.NAME,
            text_sz=30,
            text_clr=(0, 0, 0),
            game_obj=self
        )
