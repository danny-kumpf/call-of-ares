from call_of_ares.graphics.OutlinedBox import OutlinedBox
from call_of_ares.graphics.BoxWithText import BoxWithText
from call_of_ares.graphics.BoxWithImage import BoxWithImage
from call_of_ares.graphics.LabeledBoxText import LabeledBoxText
from call_of_ares.graphics.GroupOfGraphics import GroupOfGraphics
from call_of_ares.graphics.BoxContainer import BoxContainer
import call_of_ares.graphics.graphics_constants as gc
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class HeroCard(OutlinedBox):
    """
    Graphical hero card. Clickable Actions.
    """
    def __init__(self, grm, hero, size=(180, 450)):
        super().__init__(
            grm,
            size=size,
            color=(255, 255, 255),  # base img gets fully overwritten
            border_w=5
        )
        if hero.player is not None:
            player_idx = self.master.player_list.index(hero.player)
            CARD_HEADER_CLR = gc.DARK_PLAYER_COLORS[player_idx]
        else:
            # Eg, for the hero draft
            CARD_HEADER_CLR = (60, 60, 60)

        # constants
        CARD_BOX_CLR = (150, 150, 150)

        WHITE = (255, 255, 255)
        BLACK = (0, 0, 0)

        self.game_obj = hero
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
                             text_sz=self.HEADER_TEXT_SZ,
                             text_clr=WHITE,
                             border_w=self.BORDER_WIDTH)
        self.add_child('header', header, header_rect)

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
                              box_text='%i/%i' % (self.hero.BASE_HEALTH,
                                                  self.hero.BASE_HEALTH),
                              box_text_sz=32,
                              box_text_clr=BLACK,
                              box_clr=CARD_BOX_CLR,
                              border_w=self.INNER_BW,
                              border_clr=BLACK)
        self.add_child('life', life, life_rect)

        attack_rect = pygame.Rect(
            life_rect[0] + life_rect[2] - self.INNER_BW,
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
        self.add_child('attack', attack, attack_rect)

        search_rect = pygame.Rect(
            attack_rect[0] + attack_rect[2] - self.INNER_BW,
            TOP,
            (self.size[0]-2*self.BORDER_WIDTH+2*self.INNER_BW) - 2*life_rect[2] + 2*self.INNER_BW,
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
        self.add_child('search', search, search_rect)

        move_rect = pygame.Rect(
            LEFT,
            search_rect[1] + search_rect[3] - self.INNER_BW,
            self.size[0] - 2*self.BORDER_WIDTH + 2*self.INNER_BW,
            life_rect[3]#75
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
                              box_text_sz=24,
                              box_text_clr=BLACK,
                              box_clr=CARD_BOX_CLR,
                              border_w=self.INNER_BW,
                              border_clr=BLACK,
                              game_obj=self.hero.move)
        self.add_child('move', move, move_rect)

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
        self.add_child('minor_power', minor_power, minor_power_rect)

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
        self.add_child('major_power', major_power, major_power_rect)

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
        if not os.path.isfile(pic_path):
            pic_path = pic_path.replace('.png', '.jpg')
        picture_rect = pygame.Rect(
            self.BORDER_WIDTH - self.INNER_BW,
            header_rect[1] + header_rect[3] - self.INNER_BW,
            self.size[0] - 2*self.BORDER_WIDTH + 2*self.INNER_BW,
            self.offset - header_rect[3] + 2*self.INNER_BW)
        picture = BoxWithImage(grm,
                               size=picture_rect[2:],
                               img_path=pic_path,
                               border_w=self.INNER_BW)
        self.add_child('picture', picture, picture_rect)

        # TODO
        altars_rect = pygame.Rect(
            picture_rect[0],
            picture_rect[1],
            80,
            picture_rect[3])
        altars = BoxContainer(grm,
                              size=altars_rect[2:],
                              orientation=1,
                              color=(0, 0, 0, 0),
                              border_clr=(0, 0, 0, 0),
                              gap=0,
                              invisible=True)
        self.add_child('altars', altars, altars_rect)

        self.redraw()

    def get_clicked(self, pos, draft_selection=False, **kwargs):
        if draft_selection:
            return [self.hero]

        idx = self.which_rect_clicked(pos)
        if idx < 0:  # -1 is not found.
            obj_list = []
        elif idx == self.children.graphics.index(self.children['altars'][0]):
            # This is a BoxArray, so we just want to pretend we're any old
            # Graphical object with a BoxArray child.
            return super().get_clicked(pos)
        else:
            if self.children.graphics[idx].game_obj is None:
                obj_list = [self.hero]
            else:
                obj_list = [self.children.graphics[idx].game_obj]
        return obj_list

    def add_heal_altar(self, altar_graphic):
        self.children['altars'][0].add(altar_graphic)

    def use_heal_altar(self, heal_altar):
        heal_altar.graphic.switch_to_used()

    def redraw_child(self, graphic):
        """
        Bad hack here. The altar graphic has a transparent background, so we
        have to also re-draw the thing below it in order to clear it. Ugh.
        :param graphic:
        :return:
        """
        if self.accepting_updates:
            if graphic is self.children['altars'][0]:
                idx1 = self.children.graphics.index(self.children['picture'][0])
                self.draw_at(idx1)
            super().redraw_child(graphic)