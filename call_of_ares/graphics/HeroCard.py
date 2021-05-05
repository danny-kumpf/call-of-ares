from call_of_ares.graphics.LabeledBox import LabeledBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class HeroCard(LabeledBox):
    """
    Graphical hero card. Clickable Actions.
    """
    def __init__(self, grm, hero):
        super().__init__(
            grm,
            header='THE %s' % hero.NAME,
            size=(180, 450),
            text_sz=28,
            header_clr=(60, 60, 60),
            box_clr=(150, 150, 150),
            border_w=10,
        )
        self.hero = hero
        self.INNER_BW = 4

        # Set the rects for each element
        TOP = 0
        LEFT = 0 + self.BORDER_WIDTH/2 - self.INNER_BW/2
        self.life_rect = pygame.Rect(
            LEFT,
            TOP,
            (self.size[0]-self.BORDER_WIDTH+2*self.INNER_BW)//3,
            60
        )
        self.life = LifeGraphic(self.hero, self.life_rect[2:], self.INNER_BW)

        self.attack_rect = pygame.Rect(
            self.life_rect[0] + self.life_rect[2] - self.INNER_BW/2,
            TOP,
            self.life_rect[2],
            self.life_rect[3]
        )
        self.attack = AttackOrSearch(
            self.hero, 'ATTACK', self.attack_rect[2:], self.INNER_BW)

        self.search_rect = pygame.Rect(
            self.attack_rect[0] + self.attack_rect[2] - self.INNER_BW/2,
            TOP,
            (self.size[0]-self.BORDER_WIDTH+2*self.INNER_BW) - 2*self.life_rect[2],
            self.life_rect[3]
        )
        self.search = AttackOrSearch(
            self.hero, 'SEARCH', self.search_rect[2:], self.INNER_BW)

        self.move_rect = pygame.Rect(
            LEFT,
            self.search_rect[1] + self.search_rect[3] - self.INNER_BW/2,
            self.size[0] - self.BORDER_WIDTH + self.INNER_BW,
            75
        )
        self.move = MoveGraphic(
            self.hero, self.move_rect[2:], self.INNER_BW)

        self.minor_power_rect = pygame.Rect(
            LEFT,
            self.move_rect[1] + self.move_rect[3] - self.INNER_BW/2,
            self.size[0] - self.BORDER_WIDTH + self.INNER_BW,
            60
        )
        self.minor_power = PowerGraphic(
            self.hero, 'MINOR', self.minor_power_rect[2:], self.INNER_BW)

        self.major_power_rect = pygame.Rect(
            LEFT,
            self.minor_power_rect[1] + self.minor_power_rect[3] - self.INNER_BW/2,
            self.size[0] - self.BORDER_WIDTH + self.INNER_BW,
            60
        )
        self.major_power = PowerGraphic(
            self.hero, 'MAJOR', self.major_power_rect[2:], self.INNER_BW)

        self.rect_list = [
            self.life_rect,
            self.attack_rect,
            self.search_rect,
            self.move_rect,
            self.minor_power_rect,
            self.major_power_rect
        ]

        # Now move all of those rects such that the bottom edge intersects
        # the bottom inner border of the parent box
        self.offset = int(self.BOX_RECT[3]
                          - (self.major_power_rect[1] + self.major_power_rect[3])
                          + self.INNER_BW / 2
                          - self.BORDER_WIDTH / 2)
        for r in self.rect_list:
            r[1] += self.offset

        self.action_list = [
            self.life,
            self.attack,
            self.search,
            self.move,
            self.minor_power,
            self.major_power
        ]

        self.add_action_graphics()
        self.add_hero_picture()

    def update(self):
        for idx in range(len(self.action_list)):
            #self.action_list[idx].redraw()
            self.box_image.blit(self.action_list[idx].image,
                                self.rect_list[idx][0:2])
        self.redraw()

    def add_action_graphics(self):
        self.box_image.blit(self.life.image, self.life_rect[0:2])
        self.box_image.blit(self.attack.image, self.attack_rect[0:2])
        self.box_image.blit(self.search.image, self.search_rect[0:2])
        self.box_image.blit(self.move.image, self.move_rect[0:2])
        self.box_image.blit(self.minor_power.image, self.minor_power_rect[0:2])
        self.box_image.blit(self.major_power.image, self.major_power_rect[0:2])
        self.redraw()

    def add_hero_picture(self):
        pic_path = os.path.join('graphics', 'heroes_full',
                                '%s.png' % self.hero.NAME.lower())
        full_img = pygame.image.load(pic_path)
        full_rect = full_img.get_rect()
        aspect = full_rect[2]/full_rect[3]
        desired_aspect = self.BOX_RECT[2]/self.offset
        if aspect >= desired_aspect:
            cropped_size = (full_rect[3]*desired_aspect, full_rect[3])
            area_rect = ((full_rect[2] - cropped_size[0])/2,
                         0,
                         cropped_size[0],
                         cropped_size[1])
            cropped_img = pygame.Surface(cropped_size)
        else:
            cropped_size = (full_rect[2], full_rect[2]/desired_aspect)
            area_rect = (0,
                         0,
                         cropped_size[0],
                         cropped_size[1])
            cropped_img = pygame.Surface(cropped_size)
        cropped_img.blit(full_img, (0, 0), pygame.Rect(area_rect))
        cropped_img = pygame.transform.scale(
            cropped_img,
            (int(self.BOX_RECT[2]-self.BORDER_WIDTH),
             int(self.offset-self.BORDER_WIDTH/2))
        )
        self.box_image.blit(cropped_img, (self.BORDER_WIDTH/2,
                                          self.BORDER_WIDTH/2))
        self.redraw()

    def which_rect_clicked(self, pos):
        box_pos = (pos[0] - self.BOX_RECT[0],
                   pos[1] - self.BOX_RECT[1])
        for idx in range(len(self.rect_list)):
            if self.rect_list[idx].collidepoint(box_pos):
                return idx
        return -1

    def get_clicked(self, pos):
        idx = self.which_rect_clicked(pos)
        if idx <= 0:  # == 0 is life, which is not a game obj. -1 is not found.
            obj_list = []
        else:
            obj_list = [self.action_list[idx].game_obj]
        return obj_list


class LabeledBoxWithText(LabeledBox):
    """
    Version of LabeledBox that has a set_box_text() method. Takes in a string
    and just centers that single line of text in the box.
    """
    def __init__(self, grm, size, header, text_sz, box_clr, header_clr,
                 border_w, inner_text_sz):
        super().__init__(
            grm,
            header=header,
            size=size,
            text_sz=text_sz,
            box_clr=box_clr,
            header_clr=header_clr,
            border_w=border_w
        )
        self.inner_text_size = inner_text_sz

    def set_box_text(self, text):
        font = pygame.font.Font(None, self.inner_text_size)
        text_surface = font.render(text,
                                   True,
                                   (0,0,0),
                                   self.BOX_BKG_CLR)
        self.box_image.blit(
            text_surface,
            self.center_in_other_rect(self.BOX_RECT[2:],
                                      text_surface.get_rect()[2:])
        )
        self.redraw()


class PowerGraphic(LabeledBoxWithText):
    """
    Major or Minor power graphic
    """
    def __init__(self, hero, type, size, border_w):
        super().__init__(
            hero.master.grm,
            header='%s POWER' % type,
            size=size,
            text_sz=16,
            box_clr=(150, 150, 150),
            header_clr=(60, 60, 60),
            border_w=border_w,
            inner_text_sz=16
        )
        if type == 'MAJOR':
            hero.major_power.graphic = self
            self.game_obj = hero.major_power
        elif type == 'MINOR':
            hero.minor_power.graphic = self
            self.game_obj = hero.minor_power

        self.set_box_text(self.game_obj.NAME)


class MoveGraphic(LabeledBoxWithText):
    """
    Graphic showing how this hero moves
    """
    def __init__(self, hero, size, border_w):
        super().__init__(
            hero.master.grm,
            header='MOVE',
            size=size,
            text_sz=16,
            box_clr=(150, 150, 150),
            header_clr=(60, 60, 60),
            border_w=border_w,
            inner_text_sz=30
        )
        self.game_obj = hero.move
        hero.move.graphic = self

        # self.set_box_text('%i->%i  %i->%i  %i->%i %i->%i  %i->%i  %i->%i'
        #                   % (1, hero.MOVES[0], 2, hero.MOVES[1], 3, hero.MOVES[2],
        #                      4, hero.MOVES[3], 5, hero.MOVES[4], 6, hero.MOVES[5]))

        self.set_box_text('%i | %i | %i | %i | %i | %i'
                          % (hero.MOVES[0], hero.MOVES[1], hero.MOVES[2],
                             hero.MOVES[3], hero.MOVES[4], hero.MOVES[5]))


class AttackOrSearch(LabeledBoxWithText):
    """
    Graphic showing attack and search values
    """
    def __init__(self, hero, type, size, border_w):
        super().__init__(
            hero.master.grm,
            header=type,
            size=size,
            text_sz=16,
            box_clr=(150, 150, 150),
            header_clr=(60, 60, 60),
            border_w=border_w,
            inner_text_sz=30
        )
        if type == 'ATTACK':
            hero.attack.graphic = self
            self.game_obj = hero.attack
            self.set_box_text('%i' % hero.RED)
        elif type == 'SEARCH':
            hero.search_artifact.graphic = self
            hero.search_statue.graphic = self
            self.game_obj = hero.search_artifact
            self.set_box_text('%i' % hero.BLUE)


class LifeGraphic(LabeledBoxWithText):
    """
    Graphic showing the hero's base life
    """
    def __init__(self, hero, size, border_w):
        super().__init__(
            hero.master.grm,
            header='LIFE',
            size=size,
            text_sz=16,
            box_clr=(150, 150, 150),
            header_clr=(60, 60, 60),
            border_w=border_w,
            inner_text_sz=30
        )
        self.game_obj = None
        self.set_box_text('%i' % hero.BASE_HEALTH)
