from call_of_ares.graphics.generic.LabeledBoxArray import LabeledBoxArray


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
