import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.generic.OutlinedBox import OutlinedBox
from call_of_ares.graphics.generic.BoxWithText import BoxWithText
from call_of_ares.graphics.gui.Button import Button
from call_of_ares.graphics.gui.TextInputBox import TextInputBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import subprocess

class NewSingleplayerGame(OutlinedBox):
    """
    Menu screen for setting up and starting a singleplayer game.
    - Title
    - Buttons for:
        - Start Game
        - Back
    """
    def __init__(self, game_menu):
        super().__init__(size=gc.SCREEN_SIZE_PX, color=gc.WHITE, border_w=10,
                         border_clr=gc.BLACK)
        self.game_menu = game_menu
        self.settings = SingleplayerSettings()

        title_sz = (1560, 120)
        self.title = BoxWithText(
            size=title_sz,
            color=gc.LIGHT_GRAY,
            text="New Singleplayer Game",
            text_clr=gc.BLACK,
            text_sz=100,
            border_w=10,
            border_clr=gc.BLACK
        )
        title_rect = pygame.Rect(
            self.title.BORDER_WIDTH + 10,
            self.title.BORDER_WIDTH + 10,
            title_sz[0],
            title_sz[1])
        self.add_child('title', self.title, title_rect)

        # Number of players
        n_plr_sz = (500, 80)
        self.n_plr = BoxWithText(
            size=n_plr_sz,
            color=gc.LIGHT_GRAY,
            text="Number of Players",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        n_plr_rect = pygame.Rect(
            title_rect[0],
            title_rect[1] + title_rect[3] + 10,
            n_plr_sz[0],
            n_plr_sz[1])
        self.add_child('n_plr', self.n_plr, n_plr_rect)

        threep_sz = (100, 80)
        self.threep = Button(
            game_menu=self.game_menu,
            size=threep_sz,
            bg_color=gc.GREEN,
            text="3",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        fourp_sz = (100, 80)
        self.fourp = Button(
            game_menu=self.game_menu,
            size=fourp_sz,
            bg_color=gc.LIGHT_GRAY,
            text="4",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.threep.register_on_click_fn(self.set_three_player)
        self.fourp.register_on_click_fn(self.set_four_player)

        threep_rect = pygame.Rect(
            n_plr_rect[0] + n_plr_rect[2] + 10,
            n_plr_rect[1],
            threep_sz[0],
            threep_sz[1])
        self.add_child('threep', self.threep, threep_rect)

        fourp_rect = pygame.Rect(
            threep_rect[0] + threep_rect[2] + 10,
            threep_rect[1],
            fourp_sz[0],
            fourp_sz[1])
        self.add_child('fourp', self.fourp, fourp_rect)

        # Timer Settings
        timer_sz = (500, 80)
        self.timer = BoxWithText(
            size=timer_sz,
            color=gc.LIGHT_GRAY,
            text="Timer",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        timer_rect = pygame.Rect(
            n_plr_rect[0],
            n_plr_rect[1] + n_plr_rect[3] + 10,
            timer_sz[0],
            timer_sz[1])
        self.add_child('timer', self.timer, timer_rect)

        timer_on_sz = (100, 80)
        self.timer_on = Button(
            game_menu=self.game_menu,
            size=timer_on_sz,
            bg_color=gc.LIGHT_GRAY,
            text="On",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        timer_off_sz = (100, 80)
        self.timer_off = Button(
            game_menu=self.game_menu,
            size=timer_off_sz,
            bg_color=gc.GREEN,
            text="Off",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.timer_on.register_on_click_fn(self.set_timer_on)
        self.timer_off.register_on_click_fn(self.set_timer_off)

        timer_on_rect = pygame.Rect(
            timer_rect[0] + timer_rect[2] + 10,
            timer_rect[1],
            timer_on_sz[0],
            timer_on_sz[1])
        self.add_child('timer_on', self.timer_on, timer_on_rect)

        timer_off_rect = pygame.Rect(
            timer_on_rect[0] + timer_on_rect[2] + 10,
            timer_on_rect[1],
            timer_off_sz[0],
            timer_off_sz[1])
        self.add_child('timer_off', self.timer_off, timer_off_rect)

        sec_p_turn_label_sz = (250, 80)
        self.sec_p_turn_label = BoxWithText(
            size=sec_p_turn_label_sz,
            color=gc.LIGHT_GRAY,
            text="Sec/Turn",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        sec_p_turn_label_rect = pygame.Rect(
            timer_rect[0] + timer_rect[2] - sec_p_turn_label_sz[0],
            timer_rect[1] + timer_rect[3] + 10,
            sec_p_turn_label_sz[0],
            sec_p_turn_label_sz[1])
        self.add_child('sec_p_turn_label',
                       self.sec_p_turn_label,
                       sec_p_turn_label_rect)
        self.sec_p_turn_label.gray_out()

        sec_p_turn_sz = (100, 80)
        self.sec_p_turn = TextInputBox(
            game_menu=self.game_menu,
            size=sec_p_turn_sz,
            bg_color=gc.ORANGE,
            default="90",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.sec_p_turn.register_on_click_fn(self.set_sec_p_turn)
        self.sec_p_turn.register_input_validation_fn(self.is_numeric)
        sec_p_turn_rect = pygame.Rect(
            sec_p_turn_label_rect[0] + sec_p_turn_label_rect[2] + 10,
            sec_p_turn_label_rect[1],
            sec_p_turn_sz[0],
            sec_p_turn_sz[1])
        self.add_child('sec_p_turn', self.sec_p_turn, sec_p_turn_rect)
        self.sec_p_turn.gray_out()

        incr_label_sz = (250, 80)
        self.incr_label = BoxWithText(
            size=incr_label_sz,
            color=gc.LIGHT_GRAY,
            text="Increment",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        incr_label_rect = pygame.Rect(
            timer_rect[0] + timer_rect[2] - incr_label_sz[0],
            sec_p_turn_label_rect[1] + sec_p_turn_label_rect[3] + 10,
            incr_label_sz[0],
            incr_label_sz[1])
        self.add_child('incr_label', self.incr_label, incr_label_rect)
        self.incr_label.gray_out()

        incr_sz = (100, 80)
        self.incr = TextInputBox(
            game_menu=self.game_menu,
            size=incr_sz,
            bg_color=gc.ORANGE,
            default="3",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.incr.register_on_click_fn(self.set_incr)
        self.incr.register_input_validation_fn(self.is_numeric)
        incr_rect = pygame.Rect(
            incr_label_rect[0] + incr_label_rect[2] + 10,
            incr_label_rect[1],
            incr_sz[0],
            incr_sz[1])
        self.add_child('incr', self.incr, incr_rect)
        self.incr.gray_out()

        grace_label_sz = (400, 80)
        self.grace_label = BoxWithText(
            size=grace_label_sz,
            color=gc.LIGHT_GRAY,
            text="Shop Increment",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        grace_label_rect = pygame.Rect(
            timer_rect[0] + timer_rect[2] - grace_label_sz[0],
            incr_label_rect[1] + incr_label_rect[3] + 10,
            grace_label_sz[0],
            grace_label_sz[1])
        self.add_child('grace_label', self.grace_label, grace_label_rect)
        self.grace_label.gray_out()

        grace_sz = (100, 80)
        self.grace = TextInputBox(
            game_menu=self.game_menu,
            size=grace_sz,
            bg_color=gc.ORANGE,
            default="10",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.grace.register_on_click_fn(self.set_grace)
        self.grace.register_input_validation_fn(self.is_numeric)
        grace_rect = pygame.Rect(
            grace_label_rect[0] + grace_label_rect[2] + 10,
            grace_label_rect[1],
            grace_sz[0],
            grace_sz[1])
        self.add_child('grace', self.grace, grace_rect)
        self.grace.gray_out()

        # Player Names
        p1_label_sz = (700, 80)
        self.p1_label = BoxWithText(
            size=p1_label_sz,
            color=gc.LIGHT_GRAY,
            text="Player Names",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        p1_label_rect = pygame.Rect(
            fourp_rect[0] + fourp_rect[2] + 100,
            fourp_rect[1],
            p1_label_sz[0],
            p1_label_sz[1])
        self.add_child('p1_label', self.p1_label, p1_label_rect)

        p1_name_sz = (700, 80)
        self.p1_name = TextInputBox(
            game_menu=self.game_menu,
            size=p1_name_sz,
            bg_color=gc.ORANGE,
            default="Player1",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p1_name.register_on_click_fn(self.set_p1_name)
        self.p1_name.register_input_validation_fn(self.is_not_empty)
        p1_name_rect = pygame.Rect(
            p1_label_rect[0],
            p1_label_rect[1] + p1_label_rect[3] + 10,
            p1_name_sz[0],
            p1_name_sz[1])
        self.add_child('p1_name', self.p1_name, p1_name_rect)

        # p2_label_sz = (500, 80)
        # self.p2_label = BoxWithText(
        #     size=p2_label_sz,
        #     color=gc.LIGHT_GRAY,
        #     text="Player 2 Name",
        #     text_clr=gc.BLACK,
        #     text_sz=75,
        #     border_w=10,
        #     border_clr=gc.BLACK
        # )
        # p2_label_rect = pygame.Rect(
        #     p1_label_rect[0],
        #     p1_label_rect[1] + p1_label_rect[3] + 10,
        #     p2_label_sz[0],
        #     p2_label_sz[1])
        # self.add_child('p2_label', self.p2_label, p2_label_rect)

        p2_name_sz = (700, 80)
        self.p2_name = TextInputBox(
            game_menu=self.game_menu,
            size=p2_name_sz,
            bg_color=gc.ORANGE,
            default="Player2",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p2_name.register_on_click_fn(self.set_p2_name)
        self.p2_name.register_input_validation_fn(self.is_not_empty)
        p2_name_rect = pygame.Rect(
            p1_name_rect[0],
            p1_name_rect[1] + p1_name_rect[3] + 10,
            p2_name_sz[0],
            p2_name_sz[1])
        self.add_child('p2_name', self.p2_name, p2_name_rect)

        # p3_label_sz = (500, 80)
        # self.p3_label = BoxWithText(
        #     size=p3_label_sz,
        #     color=gc.LIGHT_GRAY,
        #     text="Player 3 Name",
        #     text_clr=gc.BLACK,
        #     text_sz=75,
        #     border_w=10,
        #     border_clr=gc.BLACK
        # )
        # p3_label_rect = pygame.Rect(
        #     p2_label_rect[0],
        #     p2_label_rect[1] + p2_label_rect[3] + 10,
        #     p3_label_sz[0],
        #     p3_label_sz[1])
        # self.add_child('p3_label', self.p3_label, p3_label_rect)

        p3_name_sz = (700, 80)
        self.p3_name = TextInputBox(
            game_menu=self.game_menu,
            size=p3_name_sz,
            bg_color=gc.ORANGE,
            default="Player3",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p3_name.register_on_click_fn(self.set_p3_name)
        self.p3_name.register_input_validation_fn(self.is_not_empty)
        p3_name_rect = pygame.Rect(
            p2_name_rect[0],
            p2_name_rect[1] + p2_name_rect[3] + 10,
            p3_name_sz[0],
            p3_name_sz[1])
        self.add_child('p3_name', self.p3_name, p3_name_rect)

        # p4_label_sz = (500, 80)
        # self.p4_label = BoxWithText(
        #     size=p4_label_sz,
        #     color=gc.LIGHT_GRAY,
        #     text="Player 4 Name",
        #     text_clr=gc.BLACK,
        #     text_sz=75,
        #     border_w=10,
        #     border_clr=gc.BLACK
        # )
        # self.p4_label_rect = pygame.Rect(
        #     p3_label_rect[0],
        #     p3_label_rect[1] + p3_label_rect[3] + 10,
        #     p4_label_sz[0],
        #     p4_label_sz[1])
        # self.add_child("p4_label", self.p4_label, self.p4_label_rect)
        # self.p4_label.gray_out()

        p4_name_sz = (700, 80)
        self.p4_name = TextInputBox(
            game_menu=self.game_menu,
            size=p4_name_sz,
            bg_color=gc.ORANGE,
            default="Player4",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p4_name.register_on_click_fn(self.set_p4_name)
        self.p4_name.register_input_validation_fn(self.is_not_empty)
        self.p4_name_rect = pygame.Rect(
            p3_name_rect[0],
            p3_name_rect[1] + p3_name_rect[3] + 10,
            p4_name_sz[0],
            p4_name_sz[1])
        self.add_child("p4_name", self.p4_name, self.p4_name_rect)
        self.p4_name.gray_out()

        # Timer Settings

        # Start
        start_sz = (700, 80)
        self.start = Button(
            game_menu=self.game_menu,
            size=start_sz,
            bg_color=gc.GREEN,
            text="Start Game!",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.start.register_on_click_fn(self.start_singleplayer_game)
        start_rect = pygame.Rect(450, 750, start_sz[0], start_sz[1])
        self.add_child('start', self.start, start_rect)

        back_sz = (100, 80)
        self.back = Button(
            game_menu=self.game_menu,
            size=back_sz,
            bg_color=gc.GREEN,
            text="Back",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.back.register_on_click_fn(self.game_menu.back)
        back_rect = pygame.Rect(
            title_rect[0],
            self.size[1] - back_sz[1] - self.BORDER_WIDTH - 10,
            back_sz[0],
            back_sz[1])
        self.add_child('back', self.back, back_rect)

        self.redraw()

    def set_three_player(self):
        self.threep.change_bg_color_to(gc.GREEN)
        self.fourp.change_bg_color_to(gc.LIGHT_GRAY)
        self.p4_name.gray_out()
        self.settings.n_players = 3

    def set_four_player(self):
        self.threep.change_bg_color_to(gc.LIGHT_GRAY)
        self.fourp.change_bg_color_to(gc.GREEN)
        self.p4_name.un_highlight()
        self.settings.n_players = 4

    def set_timer_on(self):
        self.timer_on.change_bg_color_to(gc.GREEN)
        self.timer_off.change_bg_color_to(gc.LIGHT_GRAY)
        self.sec_p_turn_label.un_highlight()
        self.sec_p_turn.un_highlight()
        self.incr_label.un_highlight()
        self.incr.un_highlight()
        self.grace_label.un_highlight()
        self.grace.un_highlight()
        self.settings.timer = 60

    def set_timer_off(self):
        self.timer_on.change_bg_color_to(gc.LIGHT_GRAY)
        self.timer_off.change_bg_color_to(gc.GREEN)
        self.sec_p_turn_label.gray_out()
        self.sec_p_turn.gray_out()
        self.incr_label.gray_out()
        self.incr.gray_out()
        self.grace_label.gray_out()
        self.grace.gray_out()
        self.settings.timer = None

    def set_sec_p_turn(self):
        self.settings.timer = self.sec_p_turn.text

    def is_numeric(self, value):
        try:
            float(value)
            return True
        except ValueError:
            return False

    def is_not_empty(self, user_input):
        return len(user_input) > 0

    def set_incr(self):
        self.settings.increment = self.incr.text

    def set_grace(self):
        self.settings.grace = self.grace.text

    def set_p1_name(self):
        self.settings.p1_name = self.p1_name.text

    def set_p2_name(self):
        self.settings.p2_name = self.p2_name.text

    def set_p3_name(self):
        self.settings.p3_name = self.p3_name.text

    def set_p4_name(self):
        self.settings.p4_name = self.p4_name.text

    def start_singleplayer_game(self):
        print("STARTED NEW SP GAME!")
        run_args = [r"D:\Projects\Python\call_of_ares\call_of_ares\dist\main.exe"]
        run_args += self.settings.to_arg_list()
        subprocess.run(run_args)


class SingleplayerSettings:
    n_players = 3
    timer = None
    increment = 3
    grace = 10
    p1_name = "Player1"
    p2_name = "Player2"
    p3_name = "Player3"
    p4_name = "Player4"

    def to_arg_list(self):
        arg_list = [
            "--singleplayer",
            "--players", str(self.n_players),
            "--p1_name", self.p1_name,
            "--p2_name", self.p2_name,
            "--p3_name", self.p3_name,
            "--p4_name", self.p4_name
        ]
        if self.timer is not None:
            arg_list.append("--timer")
            arg_list.append(str(self.timer))
            arg_list.append("--increment")
            arg_list.append(str(self.increment))
            arg_list.append("--grace")
            arg_list.append(str(self.grace))
        return arg_list
