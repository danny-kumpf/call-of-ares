import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.generic.BoxWithImage import BoxWithImage
from call_of_ares.graphics.generic.OutlinedBox import OutlinedBox
from call_of_ares.graphics.generic.BoxWithText import BoxWithText
from call_of_ares.graphics.gui.Button import Button
from call_of_ares.graphics.gui.TextInputBox import TextInputBox
import call_of_ares.misc.slugify as slugify
from call_of_ares.server_client.CommsMaster import CommsMaster
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import time
import threading


class JoinMultiplayerGame(BoxWithImage):
    """
    Menu screen for setting up and starting a singleplayer game.
    - Title
    - Buttons for:
        - Start Game
        - Back
    """
    def __init__(self, game_menu):
        img_path = os.path.join('graphics',
                                'backgrounds',
                                'the-knight-warrior-art.jpg')
        super().__init__(size=gc.SCREEN_SIZE_PX, img_path=img_path, border_w=10,
                         border_clr=gc.BLACK)
        self.game_menu = game_menu
        self.comms_thread = None
        self.comms_master = self.game_menu.launcher.comms_master
        self.this_client_player_name = ''

        gap = 20
        big_gap = 50
        full_w = 700
        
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

        # Player Name
        player_name_label_sz = (320, 80)
        self.player_name_label = BoxWithText(
            size=player_name_label_sz,
            color=gc.LIGHT_GRAY,
            text="Your Name",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        player_name_label_rect = pygame.Rect(
            450,
            title_rect[1] + title_sz[1] + big_gap,
            player_name_label_sz[0],
            player_name_label_sz[1])
        self.add_child('player_name_label',
                       self.player_name_label,
                       player_name_label_rect)

        player_name_sz = (360, 80)
        self.player_name = TextInputBox(
            size=player_name_sz,
            bg_color=gc.ORANGE,
            default="Anonymous",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.player_name.register_on_click_fn(self.set_player_name)
        self.player_name.register_input_validation_fn(self.is_not_empty)
        player_name_rect = pygame.Rect(
            player_name_label_rect[0] + player_name_label_rect[2] + gap,
            player_name_label_rect[1],
            player_name_sz[0],
            player_name_sz[1])
        self.add_child('player_name', self.player_name, player_name_rect)
        self.set_player_name()

        # Server IP
        server_ip_label_sz = (320, 80)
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
            player_name_label_rect[1] + player_name_label_sz[1] + big_gap,
            server_ip_label_sz[0],
            server_ip_label_sz[1])
        self.add_child('server_ip_label',
                       self.server_ip_label,
                       server_ip_label_rect)

        server_ip_sz = (360, 80)
        self.server_ip = TextInputBox(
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
            server_ip_label_rect[0] + server_ip_label_rect[2] + gap,
            server_ip_label_rect[1],
            server_ip_sz[0],
            server_ip_sz[1])
        self.add_child('server_ip', self.server_ip, server_ip_rect)

        # Connected To Server Indicator
        found_srv_label_sz = (500, 80)
        self.found_srv_label = BoxWithText(
            size=found_srv_label_sz,
            color=gc.LIGHT_GRAY,
            text="Found Server?",
            text_clr=gc.BLACK,
            text_sz=75,
            border_w=10,
            border_clr=gc.BLACK
        )
        found_srv_label_rect = pygame.Rect(
            server_ip_label_rect[0],
            server_ip_label_rect[1] + server_ip_label_rect[3] + gap,
            found_srv_label_sz[0],
            found_srv_label_sz[1])
        self.add_child('found_srv_label',
                       self.found_srv_label,
                       found_srv_label_rect)

        is_connected_sz = (700 - found_srv_label_sz[0] - gap, 80)
        self.is_connected = OutlinedBox(
            size=is_connected_sz,
            color=gc.RED,
            border_w=8,
            border_clr=gc.BLACK
        )
        self.is_connected.gray_out()

        is_connected_rect = pygame.Rect(
            found_srv_label_rect[0] + found_srv_label_rect[2] + gap,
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
            found_srv_label_rect[1] + found_srv_label_sz[1] + gap,
            conn_plrs_label_sz[0],
            conn_plrs_label_sz[1])
        self.add_child('conn_plrs_label',
                       self.conn_plrs_label,
                       conn_plrs_label_rect)

        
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
            size=find_server_sz,
            bg_color=gc.ORANGE,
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
            size=back_sz,
            bg_color=gc.ORANGE,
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

    def set_player_name(self):
        name = slugify.slugify(self.player_name.text)
        self.player_name.set_text(name)
        self.this_client_player_name = name
        self.comms_master.player_name = name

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
        self.find_server.disable()
        self.is_connected.change_bg_color_to(gc.YELLOW)
        self.is_connected.un_highlight()
        self.back.disable()
        self.player_name.disable()
        self.server_ip.disable()

        # Create a thread for the call to connect to the server. We MUST create
        # a new thread here, because of the requirement that on_click functions
        # must not hang
        connect_thread = threading.Thread(
            target=self.comms_connect,
            args=(),
            daemon=True
        )
        connect_thread.start()  # calls finish_connecting when done

    def comms_connect(self):
        self.comms_master.connect()
        self.find_server.enable()
        self.game_menu.launcher.delayed_on_click_effects.append(
            self.finish_connecting)

    def finish_connecting(self):
        """
        This function is to be called AFTER the comms master has attempted to
        connect.
        :return:
        """
        mode = self.comms_master.mode
        if mode == "SINGLEPLAYER":
            self.find_server.set_text("Not Found. Try again?")
            self.is_connected.change_bg_color_to(gc.RED)
            self.is_connected.gray_out()
            self.back.enable()
            self.player_name.enable()
            self.server_ip.enable()
        elif mode == "MULTIPLAYER":
            self.find_server.change_bg_color_to(gc.GREEN)
            self.find_server.set_text("CONNECTED. Waiting ...")
            self.find_server.disable()
            self.is_connected.change_bg_color_to(gc.GREEN)
            self.init_connection_indicators()

            # Start the main comms message listener loop. This thread never dies
            self.comms_thread = threading.Thread(
                target=self.comms_master.listen,
                args=(),
                daemon=True
            )
            self.comms_thread.start()
            print('\n[THREADS] Started comms_thread. N threads: %i'
                  % (threading.active_count()))

            # In a new thread, poll the comms master and update our connection
            # indicator graphics each time a player connects
            update_indicators_thread = threading.Thread(
                target=self.display_other_player_connections,
                args=(),
                daemon=True
            )
            update_indicators_thread.start()
            print('\n[THREADS] Started update_indicators_thread. N threads: %i'
                  % (threading.active_count()))

            # In another new thread, poll the comms master and tell the main
            # thread to start the server as soon as the comms master receives
            # the game-start signal
            wait_for_start_thread = threading.Thread(
                target=self.wait_for_start_signal,
                args=(),
                daemon=True
            )
            wait_for_start_thread.start()
            print('\n[THREADS] Started wait_for_start_thread. N threads: %i'
                  % (threading.active_count()))

    def wait_for_start_signal(self):
        interval_sec = 0.1  # check 10 times per second
        while not self.comms_master.got_start_signal:
            time.sleep(interval_sec)

        # Once all connections are in, tell the main thread to start the game
        self.game_menu.launcher.delayed_on_click_effects.append(
            self.start_multiplayer_game)

    def init_connection_indicators(self):
        self.p1_conn.un_highlight()
        self.p2_conn.un_highlight()
        self.p3_conn.un_highlight()
        self.p4_conn.un_highlight()
        if self.comms_master.settings.n_players == 3:
            self.p4_conn.change_bg_color_to(gc.LIGHT_GRAY)
            self.p4_conn.gray_out()
        if self.comms_master.n_connected >= 1:
            self.p1_conn.change_bg_color_to(gc.GREEN)
        if self.comms_master.n_connected >= 2:
            self.p2_conn.change_bg_color_to(gc.GREEN)
        if self.comms_master.n_connected >= 3:
            self.p3_conn.change_bg_color_to(gc.GREEN)
        if self.comms_master.n_connected >= 4:
            self.p4_conn.change_bg_color_to(gc.GREEN)

    def update_connection_indicators(self, n_conn):
        if n_conn >= 1:
            self.p1_conn.change_bg_color_to(gc.GREEN)
        if n_conn >= 2:
            self.p2_conn.change_bg_color_to(gc.GREEN)
        if n_conn >= 3:
            self.p3_conn.change_bg_color_to(gc.GREEN)
        if n_conn >= 4:
            self.p4_conn.change_bg_color_to(gc.GREEN)

    def display_other_player_connections(self):
        """
        Periodically read self.comms_master.n_connected, and update the
        connection indicators whenever a new player connects. Thread terminates
        when all players have connected.
        :return:
        """
        n_conn = self.comms_master.n_connected
        self.update_connection_indicators(n_conn)
        while n_conn < self.comms_master.settings.n_players:
            if self.comms_master.n_connected > n_conn:
                n_conn = self.comms_master.n_connected
                self.update_connection_indicators(n_conn)
            else:
                time.sleep(0.1)  # release GIL

    def start_multiplayer_game(self):
        print("\nSTARTED NEW MULTIPLAYER GAME!")

        # Note: neither arg is needed in multiplayer mode. Everything comes from
        #       the comms master, which is a shared obj
        self.game_menu.launcher.start_game(settings=None, log_to_load=None)