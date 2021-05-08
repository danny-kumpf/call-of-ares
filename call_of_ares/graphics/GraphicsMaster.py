from call_of_ares.graphics.LeftPanelGroup import LeftPanelGroup
from call_of_ares.graphics.BoardGraphic import BoardGraphic
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class GraphicsMaster:
    """
    This class handles the graphical interface with pygame
    """

    def __init__(self, master):
        self.master = master

        # Some constants
        self.SCREEN_SIZE_PX = (1600, 863)
        self.BOARD_RECT = pygame.Rect(771, 0, 829, 863)  # in pixels
        self.LEFT_PANEL_RECT= pygame.Rect(0, 0, 1600-829, 863)
        #self.size = (829, 863)  # in real units
        self.BKGD_CLR = (255, 255, 255)  # white

        self.PPH = 71.5  # pixels per hex from flat to flat

        self.PLAYER_COLORS = (
            (255, 0, 0),
            (11, 102, 35),
            (0, 0, 255),
            (0, 0, 0)
        )
        self.DARK_PLAYER_COLORS = (
            (120, 0, 0),
            (5, 51, 17),
            (0, 0, 120),
            (40, 40, 40)
        )
        self.LIGHT_PLAYER_COLORS = (
            (255, 175, 175),
            (193, 255, 196),
            (178, 193, 255),
            (150, 150, 150)
        )

        self.screen = pygame.display.set_mode(self.SCREEN_SIZE_PX)

        self.save_idx = 0

        self.board = BoardGraphic(self)
        self.left_panel = LeftPanelGroup(self)

        # Sounds
        self.hitmarker_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'hitmarker_sound.wav'))
        self.death_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'death_sound.mp3'))
        self.move_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'footsteps.mp3'))
        self.victory_token_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'victory_token_sound.mp3'))
        self.cancel_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'forced_redo.wav'))
        self.game_over_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'victory_fanfare.wav'))
        self.fail_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'fail.wav'))

    def save_board_image(self):
        save_name = os.path.join('graphics',
                                 'board_images',
                                 'board_image_%i.png' % self.save_idx)
        pygame.image.save(self.screen, save_name)
        self.save_idx += 1

    def redraw(self):
        self.redraw_board()
        self.draw_left_panel()
        pygame.display.update()

    def update(self):
        """
        Iterate through the board, and for each entity on the board, blit its
        BoardObjectGraphic to the screen
        :return:
        """
        self.board.update()
        self.screen.blit(self.board.image, self.BOARD_RECT[0:2])
        self.draw_left_panel()
        pygame.display.update()

    def draw_left_panel(self):
        self.left_panel.active.redraw()
        self.screen.blit(self.left_panel.active.image, self.LEFT_PANEL_RECT[0:2])

    def redraw_board(self):
        self.screen.blit(self.board.image, self.BOARD_RECT[0:2])
        pygame.display.update()

    def add_hero_card(self, hero):
        idx = self.master.player_list.index(hero.player)
        self.left_panel[idx].add_hero_card(hero.hero_card_graphic)
        self.left_panel[idx].redraw()

    def add_artifact(self, player, artifact):
        idx = self.master.player_list.index(player)
        self.left_panel[idx].children['consumables'][0].add(artifact.graphic)
        self.left_panel[idx].redraw()

    def add_altar(self, player, altar):
        idx = self.master.player_list.index(player)
        self.left_panel[idx].children['consumables'][0].add(altar.graphic)
        self.left_panel[idx].redraw()

    def add_blessing(self, player, blessing):
        idx = self.master.player_list.index(player)
        self.left_panel[idx].children['blessings'][0].add(blessing.graphic)
        self.left_panel[idx].redraw()

    def add_available_blessing(self, blessing):
        for idx in range(self.master.N_PLAYERS):
            self.left_panel[idx].children['store'][0].add_blessing(
                blessing.graphic)
            self.left_panel[idx].redraw()

    def remove_available_blessing(self, blessing):
        for idx in range(self.master.N_PLAYERS):
            self.left_panel[idx].children['store'][0].remove_blessing(
                blessing.graphic)
            self.left_panel[idx].redraw()

    def move_die(self, die, mv_from, mv_to):
        """
        Move a die from mv_from to mv_to. If mv_from is None, then we're addding
        a totally new die. If mv_to is None, then we're removing a die.
        :param die:
        :param mv_from:
        :param mv_to:
        :return:
        """
        idx = die.player.index
        if mv_from is not None:
            self.left_panel[idx].dice_containers[mv_from].remove(die.graphic)
        if mv_to is not None:
            self.left_panel[idx].dice_containers[mv_to].add(die.graphic)
        self.left_panel[idx].redraw()
        self.redraw()

    def get_clicked(self, pos):
        obj_list = []

        # Figure out which panel the click was on
        if self.BOARD_RECT.collidepoint(pos):
            inner_pos = (pos[0] - self.BOARD_RECT[0],
                         pos[1] - self.BOARD_RECT[1])
            obj_list = self.board.get_clicked(inner_pos)
            print('%s: %s' % (inner_pos,
                              ', '.join([obj.NAME for obj in obj_list])))
        elif self.LEFT_PANEL_RECT.collidepoint(pos):
            inner_pos = (pos[0] - self.LEFT_PANEL_RECT[0],
                         pos[1] - self.LEFT_PANEL_RECT[1])
            obj_list = self.left_panel.active.get_clicked(inner_pos)
            if len(obj_list) == 0:
                self.left_panel.increment_active_panel()
                self.redraw()
            else:
                print('%s: %s' % (inner_pos,
                                  ', '.join([obj.NAME for obj in obj_list])))
        return obj_list

    # Sounds
    def play_hitmarker(self):
        pygame.mixer.Sound.play(self.hitmarker_sound)

    def play_death(self):
        pygame.mixer.Sound.play(self.death_sound)

    def play_move(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.move_sound)

    def play_victory_token(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.victory_token_sound)

    def play_cancel(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.cancel_sound)

    def play_game_over(self):
        pygame.mixer.Sound.play(self.game_over_sound)

    def play_fail(self):
        pygame.mixer.Sound.play(self.fail_sound)
