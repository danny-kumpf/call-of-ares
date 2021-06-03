from call_of_ares.graphics.OutlinedBox import OutlinedBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxArray(OutlinedBox):
    """
    Outlined box that contains a grid array of objects. Number of rows and
    columns are configurable, as is space between items. When added, items are
    re-scaled to fit in their spot, with unchanged aspect ratio.
    """
    def __init__(self, grm, size, dimensions, color, border_w=4,
                 border_clr=(0, 0, 0), gap=10, game_obj=None):
        super().__init__(
            grm,
            size,
            color,
            border_w=border_w,
            border_clr=border_clr,
            game_obj=game_obj
        )
        self.n_along_x = dimensions[0]
        self.n_along_y = dimensions[1]
        self.n_added = 0
        self.GAP = gap  # nominal gap between items

        # self.bounding_rects[idx][jdx] is the pygame.Rect within this object
        # that fully bounds the idx, jdx array graphic
        self.bounding_rects = []
        self.calculate_bounding_rects()

        self.redraw()

    def calculate_bounding_rects(self):
        inner_sz = (self.size[0] - 2*self.BORDER_WIDTH,
                    self.size[1] - 2*self.BORDER_WIDTH)

        bb_x_wdth = (inner_sz[0] - self.GAP*(1 + self.n_along_x))//self.n_along_x
        bb_y_wdth = (inner_sz[1] - self.GAP*(1 + self.n_along_y))//self.n_along_y

        for idx in range(self.n_along_x):
            self.bounding_rects.append([])
            bb_left = (1+idx) * self.GAP + idx * bb_x_wdth
            for jdx in range(self.n_along_y):
                bb_top = (1+jdx) * self.GAP + jdx * bb_y_wdth
                self.bounding_rects[idx].append(
                    pygame.Rect(self.BORDER_WIDTH + bb_left,
                                self.BORDER_WIDTH + bb_top,
                                bb_x_wdth,
                                bb_y_wdth)
                )

    def add(self, graphic, idx=None, jdx=None, name=None):
        """
        Transform the graphic so that it fits in its bounding_rect, then place
        it in its correct location
        :param graphic:
        :param idx:
        :param jdx:
        :return:
        """
        if idx is None and jdx is None:
            idx = self.n_added % self.n_along_x
            jdx = self.n_added // self.n_along_x

        if name is None:
            name = 'item_%i_%i' % (idx, jdx)
        self.add_child(name,
                       graphic,
                       self.scale_and_center(graphic,
                                             self.bounding_rects[idx][jdx])
        )
        self.n_added += 1
        self.redraw()

    # def get_clicked(self, pos, **kwargs):
    #     idx = self.which_rect_clicked(pos)
    #     if idx < 0:
    #         obj_list = []
    #     else:
    #         obj_list = [self.children.graphics[idx].game_obj]
    #     return obj_list

    def scale_and_center(self, graphic, rect):
        """
        Scale the graphic so that it fits into rect, without changing its aspect
        ratio, and center it in rect. Return the rect at whcih the graphic
        should be drawn relative to self.
        :param image:
        :param rect:
        :return:
        """
        scale = max(graphic.size[0]/rect[2], graphic.size[1]/rect[3])
        new_size = (int(graphic.size[0]/scale), int(graphic.size[1]/scale))
        offsets = self.center_outer_inner(rect[2:], new_size)
        return pygame.Rect(
            rect[0] + offsets[0],
            rect[1] + offsets[1],
            new_size[0],
            new_size[1]
        )

    def draw_at(self, idx):
        """
        Draw our child sub-graphic at this index onto our image. We have to
        override, becuase when we blit children, we need to scale them.
        :param idx:
        :return:
        """
        scaled_img = pygame.transform.scale(
            self.children.graphics[idx].image,
            self.children.rects[idx][2:]
        )
        self.blit(scaled_img, self.children.rects[idx][0:2])

    def get_bounding_rect_size(self):
        return self.bounding_rects[0][0][2:]
