from call_of_ares.abstract.Action import Action
from call_of_ares.graphics.generic.BoxWithText import BoxWithText


class PopUpAction(Action):
    """
    This class lets you put options in the "MISC" box, eg for Fortitude
    """
    descriptions = {
        "MINOR": "Take a MINOR REWARD.",
        "1": "Set the die value to a 1.",
        "2": "Set the die value to a 2.",
        "3": "Set the die value to a 3.",
        "4": "Set the die value to a 4.",
        "5": "Set the die value to a 5.",
        "6": "Set the die value to a 6.",
        "CONFIRM": "Confirm this action",
        "FAIL": "End this action and move the die to the USED POOL",
        "ACCEPT": "Accept this die value without further modification",
        "HIT": "Automatically HIT the target hero",
        "COPY": "Copy the effect of any ARTIFACT owned by the target hero",
        "RR": "Re-Roll this die",
        "+1": "Add 1 to the die roll",
        "KEEP": "Place this die back in the READY POOL (cancel this use of"
                " ADEPT ATTACK)"
    }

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
            size=(80, 65),
            color=(150, 150, 150),
            text=self.NAME,
            text_sz=30,
            text_clr=(0, 0, 0),
            game_obj=self
        )

    def get_description(self):
        if self.NAME in self.descriptions:
            return self.descriptions[self.NAME]
        return "[no description available]"
