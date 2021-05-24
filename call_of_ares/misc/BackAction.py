from call_of_ares.abstract.Action import Action
from call_of_ares.graphics.BoxWithText import BoxWithText


class BackAction(Action):
    """
    Action that lets a player cancel the current selection and go back
    """
    def __init__(self, player):
        super().__init__(player)
        self.link_grpahic()
        self.NAME = 'BACK'

    def get_text(self, cancel_effect=None):
        if cancel_effect is None:
            text = 'BACK'
        else:
            text = cancel_effect
        return text

    def use(self):
        return -1

    def link_grpahic(self):
        self.graphic = BoxWithText(
            self.master.grm,
            size=(80, 65),
            color=(150, 150, 150),
            text=self.get_text(),
            text_sz=30,
            text_clr=(0, 0, 0),
            game_obj=self
        )
        self.master.grm.add_misc_action(self)