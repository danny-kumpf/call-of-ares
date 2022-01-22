import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.generic.OutlinedBox import OutlinedBox
from call_of_ares.graphics.generic.BoxWithText import BoxWithText
from call_of_ares.graphics.gui.Button import Button
from call_of_ares.graphics.gui.TextInputBox import TextInputBox
from call_of_ares.misc.Settings import Settings
from call_of_ares.server_client.CommsMaster import CommsMaster
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import subprocess


class JoinMultiplayerGame(OutlinedBox):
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
        self.settings = Settings()
        self.comms_master = CommsMaster(None)

        title_sz = (1560, 120)
        self.title = BoxWithText(
            size=title_sz,
            color=gc.LIGHT_GRAY,
            text="Join Multiplayer Game",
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

        # Server IP
        server_ip_label_sz = (700, 80)
        self.server_ip_label = BoxWithText(
            size=server_ip_label_sz,
            color=gc.LIGHT_GRAY,
            text="Server IP",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        server_ip_label_rect = pygame.Rect(
            450,
            title_rect[1] + title_sz[1] + 20,
            server_ip_label_sz[0],
            server_ip_label_sz[1])
        self.add_child('server_ip_label',
                       self.server_ip_label,
                       server_ip_label_rect)

        server_ip_sz = (700, 80)
        self.server_ip = TextInputBox(
            game_menu=self.game_menu,
            size=server_ip_sz,
            bg_color=gc.ORANGE,
            default="96.248.86.254",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.server_ip.register_on_click_fn(self.set_server_ip)
        self.server_ip.register_input_validation_fn(self.is_not_empty)
        server_ip_rect = pygame.Rect(
            server_ip_label_rect[0],
            server_ip_label_rect[1] + server_ip_label_rect[3] + 10,
            server_ip_sz[0],
            server_ip_sz[1])
        self.add_child('server_ip', self.server_ip, server_ip_rect)

        # Connected To Server Indicator
        found_srv_label_sz = (500, 80)
        self.found_srv_label = BoxWithText(
            size=found_srv_label_sz,
            color=gc.LIGHT_GRAY,
            text="Found Server",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        found_srv_label_rect = pygame.Rect(
            server_ip_rect[0],
            server_ip_rect[1] + server_ip_rect[3] + 50,
            found_srv_label_sz[0],
            found_srv_label_sz[1])
        self.add_child('found_srv_label',
                       self.found_srv_label,
                       found_srv_label_rect)

        is_connected_sz = (server_ip_sz[0] - found_srv_label_sz[0] - 10, 80)
        self.is_connected = OutlinedBox(
            size=is_connected_sz,
            color=gc.RED,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.is_connected.gray_out()

        is_connected_rect = pygame.Rect(
            found_srv_label_rect[0] + found_srv_label_rect[2] + 10,
            found_srv_label_rect[1],
            is_connected_sz[0],
            is_connected_sz[1])
        self.add_child('is_connected', self.is_connected, is_connected_rect)

        # Connected Players
        conn_plrs_label_sz = (700, 80)
        self.conn_plrs_label = BoxWithText(
            size=conn_plrs_label_sz,
            color=gc.LIGHT_GRAY,
            text="Connected Players",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        conn_plrs_label_rect = pygame.Rect(
            450,
            found_srv_label_rect[1] + found_srv_label_sz[1] + 50,
            conn_plrs_label_sz[0],
            conn_plrs_label_sz[1])
        self.add_child('conn_plrs_label',
                       self.conn_plrs_label,
                       conn_plrs_label_rect)

        gap = 10
        sz0 = (conn_plrs_label_sz[0] - 3*gap)//4
        p1_conn_sz = (sz0, 80)
        self.p1_conn = OutlinedBox(
            size=p1_conn_sz,
            color=gc.RED,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p1_conn.gray_out()
        p1_conn_rect = pygame.Rect(
            conn_plrs_label_rect[0],
            conn_plrs_label_rect[1] + conn_plrs_label_sz[1] + gap,
            p1_conn_sz[0],
            p1_conn_sz[1])
        self.add_child('p1_conn', self.p1_conn, p1_conn_rect)

        p2_conn_sz = (sz0, 80)
        self.p2_conn = OutlinedBox(
            size=p2_conn_sz,
            color=gc.RED,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p2_conn.gray_out()
        p2_conn_rect = pygame.Rect(
            p1_conn_rect[0] + p1_conn_sz[0] + gap,
            p1_conn_rect[1],
            p2_conn_sz[0],
            p2_conn_sz[1])
        self.add_child('p2_conn', self.p2_conn, p2_conn_rect)

        p3_conn_sz = (sz0, 80)
        self.p3_conn = OutlinedBox(
            size=p3_conn_sz,
            color=gc.RED,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p3_conn.gray_out()
        p3_conn_rect = pygame.Rect(
            p2_conn_rect[0] + p2_conn_sz[0] + gap,
            p1_conn_rect[1],
            p3_conn_sz[0],
            p3_conn_sz[1])
        self.add_child('p3_conn', self.p3_conn, p3_conn_rect)

        p4_conn_sz = (sz0, 80)
        self.p4_conn = OutlinedBox(
            size=p4_conn_sz,
            color=gc.RED,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.p4_conn.gray_out()
        p4_conn_rect = pygame.Rect(
            p3_conn_rect[0] + p3_conn_sz[0] + gap,
            p1_conn_rect[1],
            p4_conn_sz[0],
            p4_conn_sz[1])
        self.add_child('p4_conn', self.p4_conn, p4_conn_rect)

        # Start
        find_server_sz = (700, 80)
        self.find_server = Button(
            game_menu=self.game_menu,
            size=find_server_sz,
            bg_color=gc.GREEN,
            text="Search for Server",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.find_server.register_on_click_fn(self.look_for_server)
        find_server_rect = pygame.Rect(
            450, 750, find_server_sz[0], find_server_sz[1])
        self.add_child('find_server', self.find_server, find_server_rect)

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

    def set_server_ip(self):
        self.comms_master.set_server_ip(self.server_ip.text)

    def is_numeric(self, value):
        try:
            float(value)
            return True
        except ValueError:
            return False

    def is_not_empty(self, user_input):
        return len(user_input) > 0

    def look_for_server(self):
        self.find_server.set_text("Looking for server...")
        self.is_connected.change_bg_color_to(gc.YELLOW)
        self.is_connected.un_highlight()
        mode = self.comms_master.connect()
        if mode == "SINGLEPLAYER":
            self.find_server.set_text("NOPE LOL")
            self.is_connected.change_bg_color_to(gc.RED)
            self.is_connected.gray_out()
        elif mode == "MULTIPLAYER":
            self.find_server.set_text("CONNECTED. Waiting for players...")
            self.is_connected.change_bg_color_to(gc.GREEN)



        # or something...
        # self.game_menu.game = GameMaster(args)
        # self.game_menu.exited_menu = True
