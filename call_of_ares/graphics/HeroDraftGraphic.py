from call_of_ares.graphics.LabeledBoxArray import LabeledBoxArray
from call_of_ares.graphics.BoxWithText import BoxWithText


class HeroDraftGraphic(LabeledBoxArray):
    """
    Graphic that covers the whole screen and shows all draftable heroes
    """
    def __init__(self, grm):
        super().__init__(
            size=grm.BOARD_RECT[2:],
            dimensions=(5, 2),
            text='HERO DRAFT',
            text_sz=50,
            text_clr=(255, 255, 255),
            header_clr=(60, 60, 60),
            box_clr=(255, 255, 255),
            border_w=10,
            border_clr=(0, 0, 0)
        )
        self.grm = grm
        self.master = self.grm.master
        for h in self.master.draftable_heroes:
            self.add(h.graphic)

    # def get_clicked(self, pos, **kwargs):
    #     """
    #     Given the mouse position of a click (internal coordinates for the click
    #     within this object's image), return the list of game objects that the
    #     click was on.
    #     :param pos:
    #     :return:
    #     """
    #     idx = self.which_rect_clicked(pos)
    #     if idx < 0:
    #         obj_list = []
    #     else:
    #         obj_list = [self.children.graphics[idx].hero]
    #     return obj_list
