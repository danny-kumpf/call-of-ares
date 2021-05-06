from call_of_ares.graphics.OutlinedBox import OutlinedBox
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.BoxWithImage import BoxWithImage
from call_of_ares.graphics.LabeledBoxText import LabeledBoxText
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class HeroCard(OutlinedBox):
    """
    Graphical hero card. Clickable Actions.
    """
    def __init__(self, grm, hero):
        super().__init__(
            grm,
            size=(180, 450),
            color=(255, 255, 255),  # gets fully overwritten
            border_w=5
        )

        # constants
        CARD_BOX_CLR = (150, 150, 150)
        CARD_HEADER_CLR = (60, 60, 60)
        WHITE = (255, 255, 255)
        BLACK = (0, 0, 0)

        self.hero = hero
        self.INNER_BW = 2
        self.children = GroupOfGraphics()

        # Create the header
        self.HEADER_TEXT_SZ = 28
        header_rect = pygame.Rect(0, 0, self.size[0],
                                  self.HEADER_TEXT_SZ+5+2*self.INNER_BW)
        header = BoxWithText(grm,
                             size=header_rect[2:],
                             color=CARD_HEADER_CLR,
                             text='THE %s' % hero.NAME,
                             text_sz=28,
                             text_clr=WHITE,
                             border_w=self.BORDER_WIDTH)
        self.children.add('header', header, header_rect, self)

        # Set the rects for each action element
        TOP = 0
        LEFT = 0 + self.BORDER_WIDTH - self.INNER_BW
        life_rect = pygame.Rect(
            LEFT,
            TOP,
            (self.size[0]-2*self.BORDER_WIDTH+4*self.INNER_BW)//3,
            60)
        life = LabeledBoxText(grm,
                              size=life_rect[2:],
                              header_text='LIFE',
                              header_text_sz=16,
                              header_text_clr=WHITE,
                              header_clr=CARD_HEADER_CLR,
                              box_text='%i' % self.hero.BASE_HEALTH,
                              box_text_sz=32,
                              box_text_clr=BLACK,
                              box_clr=CARD_BOX_CLR,
                              border_w=self.INNER_BW,
                              border_clr=BLACK)
        self.children.add('life', life, life_rect, self)

        attack_rect = pygame.Rect(
            life_rect[0] + life_rect[2] - self.INNER_BW/2,
            TOP,
            life_rect[2],
            life_rect[3])
        attack = LabeledBoxText(grm,
                                size=attack_rect[2:],
                                header_text='ATTACK',
                                header_text_sz=16,
                                header_text_clr=WHITE,
                                header_clr=CARD_HEADER_CLR,
                                box_text='%i' % self.hero.RED,
                                box_text_sz=32,
                                box_text_clr=BLACK,
                                box_clr=CARD_BOX_CLR,
                                border_w=self.INNER_BW,
                                border_clr=BLACK,
                                game_obj=self.hero.attack)
        self.children.add('attack', attack, attack_rect, self)

        search_rect = pygame.Rect(
            attack_rect[0] + attack_rect[2] - self.INNER_BW/2,
            TOP,
            (self.size[0]-2*self.BORDER_WIDTH+2*self.INNER_BW) - 2*life_rect[2] +self.INNER_BW,
            life_rect[3]
        )
        search = LabeledBoxText(grm,
                                size=search_rect[2:],
                                header_text='SEARCH',
                                header_text_sz=16,
                                header_text_clr=WHITE,
                                header_clr=CARD_HEADER_CLR,
                                box_text='%i' % self.hero.BLUE,
                                box_text_sz=32,
                                box_text_clr=BLACK,
                                box_clr=CARD_BOX_CLR,
                                border_w=self.INNER_BW,
                                border_clr=BLACK,
                                game_obj=self.hero.search_artifact)
        self.children.add('search', search, search_rect, self)

        move_rect = pygame.Rect(
            LEFT,
            search_rect[1] + search_rect[3] - self.INNER_BW,
            self.size[0] - 2*self.BORDER_WIDTH + 2*self.INNER_BW,
            75
        )
        move_text = ('%i | %i | %i | %i | %i | %i'
                    % (hero.MOVES[0], hero.MOVES[1], hero.MOVES[2],
                       hero.MOVES[3], hero.MOVES[4], hero.MOVES[5]))
        move = LabeledBoxText(grm,
                              size=move_rect[2:],
                              header_text='MOVE',
                              header_text_sz=16,
                              header_text_clr=WHITE,
                              header_clr=CARD_HEADER_CLR,
                              box_text=move_text,
                              box_text_sz=28,
                              box_text_clr=BLACK,
                              box_clr=CARD_BOX_CLR,
                              border_w=self.INNER_BW,
                              border_clr=BLACK,
                              game_obj=self.hero.move)
        self.children.add('move', move, move_rect, self)

        minor_power_rect = pygame.Rect(
            LEFT,
            move_rect[1] + move_rect[3] - self.INNER_BW,
            move_rect[2],
            60
        )
        minor_power = LabeledBoxText(grm,
                                     size=minor_power_rect[2:],
                                     header_text='MINOR POWER',
                                     header_text_sz=16,
                                     header_text_clr=WHITE,
                                     header_clr=CARD_HEADER_CLR,
                                     box_text=self.hero.minor_power.NAME,
                                     box_text_sz=20,
                                     box_text_clr=BLACK,
                                     box_clr=CARD_BOX_CLR,
                                     border_w=self.INNER_BW,
                                     border_clr=BLACK,
                                     game_obj=self.hero.minor_power)
        self.children.add('minor_power', minor_power, minor_power_rect, self)

        major_power_rect = pygame.Rect(
            LEFT,
            minor_power_rect[1] + minor_power_rect[3] - self.INNER_BW,
            move_rect[2],
            60
        )
        major_power = LabeledBoxText(grm,
                                     size=minor_power_rect[2:],
                                     header_text='MAJOR POWER',
                                     header_text_sz=16,
                                     header_text_clr=WHITE,
                                     header_clr=CARD_HEADER_CLR,
                                     box_text=self.hero.major_power.NAME,
                                     box_text_sz=20,
                                     box_text_clr=BLACK,
                                     box_clr=CARD_BOX_CLR,
                                     border_w=self.INNER_BW,
                                     border_clr=BLACK,
                                     game_obj=self.hero.major_power)
        self.children.add('major_power', major_power, major_power_rect, self)

        # Now move all of those rects such that the bottom edge intersects
        # the bottom inner border of the parent box
        self.offset = int(self.size[1]
                          - (major_power_rect[1] + major_power_rect[3])
                          + self.INNER_BW
                          - self.BORDER_WIDTH)
        for idx in range(self.children.n):
            if self.children.names[idx] != 'header':
                self.children.rects[idx][1] += self.offset

        # Do this after the above, because we need to calculate the picture's
        # bounding box first
        pic_path = os.path.join('graphics', 'heroes_full',
                                '%s.png' % self.hero.NAME.lower())
        picture_rect = pygame.Rect(
            self.BORDER_WIDTH - self.INNER_BW,
            header_rect[1] + header_rect[3] - self.INNER_BW,
            self.size[0] - 2*self.BORDER_WIDTH + 2*self.INNER_BW,
            self.offset - header_rect[3] + 2*self.INNER_BW)
        picture = BoxWithImage(grm,
                               size=picture_rect[2:],
                               img_path=pic_path,
                               border_w=self.INNER_BW)
        self.children.add('picture', picture, picture_rect, self)

        self.redraw()

    def redraw(self):
        """
        Redraw all children
        :return:
        """
        # Dont need to refresh base image. No overlap or movement of children.
        for idx in range(self.children.n):
            self.draw_at(idx)
        if self.parent is not None:
            self.parent.redraw_child(self)

    def draw_at(self, idx):
        """
        Draw the child graphic at this index.
        :param idx:
        :return:
        """
        self.image.blit(self.children.graphics[idx].image,
                        self.children.rects[idx][0:2])

    def redraw_child(self, graphic):
        idx = self.children.find(graphic)
        if idx >= 0:
            self.draw_at(idx)

    def which_rect_clicked(self, pos):
        for idx in range(self.children.n):
            if self.children.rects[idx].collidepoint(pos):
                return idx
        return -1

    def get_clicked(self, pos):
        idx = self.which_rect_clicked(pos)
        if idx <= 0:  # == 0 is life, which is not a game obj. -1 is not found.
            obj_list = []
        else:
            obj_list = [self.children.graphics[idx].game_obj]
        return obj_list


# class LabeledBoxWithText(LabeledBox):
#     """
#     Version of LabeledBox that has a set_box_text() method. Takes in a string
#     and just centers that single line of text in the box.
#     """
#     def __init__(self, grm, size, header, text_sz, box_clr, header_clr,
#                  border_w, inner_text_sz):
#         super().__init__(
#             grm,
#             header=header,
#             size=size,
#             text_sz=text_sz,
#             box_clr=box_clr,
#             header_clr=header_clr,
#             border_w=border_w
#         )
#         self.inner_text_size = inner_text_sz
#
#     def set_box_text(self, text):
#         font = pygame.font.Font(None, self.inner_text_size)
#         text_surface = font.render(text,
#                                    True,
#                                    (0,0,0),
#                                    self.BOX_BKG_CLR)
#         self.box_image.blit(
#             text_surface,
#             self.center_outer_inner(self.BOX_RECT[2:],
#                                     text_surface.get_rect()[2:])
#         )
#         self.redraw()
#
#
# class PowerGraphic(LabeledBoxWithText):
#     """
#     Major or Minor power graphic
#     """
#     def __init__(self, hero, type, size, border_w):
#         super().__init__(
#             hero.master.grm,
#             header='%s POWER' % type,
#             size=size,
#             text_sz=16,
#             box_clr=(150, 150, 150),
#             header_clr=(60, 60, 60),
#             border_w=border_w,
#             inner_text_sz=16
#         )
#         if type == 'MAJOR':
#             hero.major_power.graphic = self
#             self.game_obj = hero.major_power
#         elif type == 'MINOR':
#             hero.minor_power.graphic = self
#             self.game_obj = hero.minor_power
#
#         self.set_box_text(self.game_obj.NAME)
#
#
# class MoveGraphic(LabeledBoxWithText):
#     """
#     Graphic showing how this hero moves
#     """
#     def __init__(self, hero, size, border_w):
#         super().__init__(
#             hero.master.grm,
#             header='MOVE',
#             size=size,
#             text_sz=16,
#             box_clr=(150, 150, 150),
#             header_clr=(60, 60, 60),
#             border_w=border_w,
#             inner_text_sz=30
#         )
#         self.game_obj = hero.move
#         hero.move.graphic = self
#
#         # self.set_box_text('%i->%i  %i->%i  %i->%i %i->%i  %i->%i  %i->%i'
#         #                   % (1, hero.MOVES[0], 2, hero.MOVES[1], 3, hero.MOVES[2],
#         #                      4, hero.MOVES[3], 5, hero.MOVES[4], 6, hero.MOVES[5]))
#
#         self.set_box_text('%i | %i | %i | %i | %i | %i'
#                           % (hero.MOVES[0], hero.MOVES[1], hero.MOVES[2],
#                              hero.MOVES[3], hero.MOVES[4], hero.MOVES[5]))
#
#
# class AttackOrSearch(LabeledBoxWithText):
#     """
#     Graphic showing attack and search values
#     """
#     def __init__(self, hero, type, size, border_w):
#         super().__init__(
#             hero.master.grm,
#             header=type,
#             size=size,
#             text_sz=16,
#             box_clr=(150, 150, 150),
#             header_clr=(60, 60, 60),
#             border_w=border_w,
#             inner_text_sz=30
#         )
#         if type == 'ATTACK':
#             hero.attack.graphic = self
#             self.game_obj = hero.attack
#             self.set_box_text('%i' % hero.RED)
#         elif type == 'SEARCH':
#             hero.search_artifact.graphic = self
#             hero.search_statue.graphic = self
#             self.game_obj = hero.search_artifact
#             self.set_box_text('%i' % hero.BLUE)
#
#
# class LifeGraphic(LabeledBoxWithText):
#     """
#     Graphic showing the hero's base life
#     """
#     def __init__(self, hero, size, border_w):
#         super().__init__(
#             hero.master.grm,
#             header='LIFE',
#             size=size,
#             text_sz=16,
#             box_clr=(150, 150, 150),
#             header_clr=(60, 60, 60),
#             border_w=border_w,

#             inner_text_sz=30
#         )
#         self.game_obj = None
#         self.set_box_text('%i' % hero.BASE_HEALTH)
