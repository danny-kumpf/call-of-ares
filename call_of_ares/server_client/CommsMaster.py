from call_of_ares.misc.Settings import Settings
from call_of_ares.misc.GameLog import GameLog
from call_of_ares.server_client.Message import Message
import socket
import struct
from collections import deque
import time


class CommsMaster:
    """
    This class handles all socket communication with the server.
    """
    def __init__(self, ip=None):
        # GameMaster object starts out as None, gets set once the game is
        # instantiated
        self.master = None

        if ip is not None:
            self.SERVER = ip
        else:
            # self.SERVER = "192.168.1.183"  # desktop ip at home
            # self.SERVER = '192.168.1.199'  # laptop ip at 63 monroe
            # self.SERVER = '73.33.133.175'  # laptop public ip at home?
            self.SERVER = '96.248.86.254'  # public, desktop at home
        
        # Server constants
        self.HEADER = 64
        self.PORT = 62714
        self.FORMAT = 'utf-8'
        self.DISCONNECT_MESSAGE = Message("DISCONNECT", "Client disconnected")

        self.GAME_START_MESSAGE = '\n[SERVER] All players connected! Starting game!'

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Game options
        self.settings = Settings()
        self.game_log = GameLog(self.settings)

        # For loading from the server
        self.log_name = None
        self.player_number = None
        self.is_loading = False

        self.player_name = ""

        self.mode = "SINGLEPLAYER"

        self.n_connected = 0
        self.is_re_connecting = False
        self.got_start_signal = False

        # These functions are called when their respective message type is
        # received from the server. This list can grow. On-recv functions must
        # not hang; they will hold up the message listener if they do.
        self.on_receive_functions = {
            "GAME_INPUT": self.handle_game_input,
            "MINORS_CHECKBOX": self.handle_minors_checkbox,
            "PLAYER_NAMES": self.parse_and_update_player_names,
            "PLAYER_NUMBER": self.parse_and_update_player_number,
            "N_CONNECTED": self.parse_and_update_n_connected,
            "GAME_START": self.handle_start_game
        }
        self.game_input_queue = deque()

    def link_with_game(self, game_master):
        self.master = game_master

    def unlink_from_game(self):
        self.master = None

    def reset_socket(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def get_addr(self):
        return self.SERVER, self.PORT

    def connect(self, singleplayer=False):
        if singleplayer:
            self.mode = "SINGLEPLAYER"
        try:
            # Connect to the server socket
            self.client.settimeout(2)
            self.client.connect(self.get_addr())
            self.set_up_ConnectionResetError()
            self.client.settimeout(None)

            # Receive and parse the intro message
            intro_msg = self.receive_message()
            self.parse_intro_message(intro_msg)
            self.mode = "MULTIPLAYER"

            if not self.is_re_connecting and not self.is_loading:
                # Send our name to the server
                self.send_message(Message("CLIENT_NAME", self.player_name))

        except (ConnectionRefusedError, socket.timeout, socket.gaierror):
            self.reset_socket()
            self.mode = "SINGLEPLAYER"

        return self.mode

    # def wait_for_players(self):
    #     """
    #     Wait for the GAME START signal from the server. Handle all messages that
    #     come in while we wait.
    #     :return:
    #     """
    #     message = Message()
    #     while message.type != "GAME_START":
    #         message = self.receive_message()
    #         self.handle_message(message)
    #         # is_name_msg = self.parse_and_update_player_names(message)
    #         # if is_name_msg:
    #         #     continue
    #         #
    #         # is_n_conn_msg = self.parse_and_update_n_connected(message)
    #         # if is_n_conn_msg:
    #         #     continue
    #         #
    #         # is_player_num_msg = self.parse_and_update_player_number(message)

    def listen(self):
        """
        Start an infinite loop that listens to the server and parses messages.
        This function hangs forever, so it's intended to be run in its own
        thread. When we receive a message, call the corresponding on-receive
        function for that message type.
        """
        while True:
            msg = self.receive_message()  # releases GIL while waiting
            self.handle_message(msg)

    def handle_message(self, message):
        """
        Given a server message, call whatever function we've designated should
        be called when we receive this type of message. (Some types do not
        require any function to be called)
        """
        if message.type in self.on_receive_functions:
            self.on_receive_functions[message.type](message)

    def handle_game_input(self, msg):
        tokens = msg.content.split("|")
        sending_player = tokens[0]
        print("my name: %s, sending player: %s" % (self.player_name, sending_player))
        if sending_player != self.player_name:
            self.game_input_queue.append(tokens[2])

    def handle_minors_checkbox(self, msg):
        """
        Switch the only_minors flag for the player indicated in the message,
        as long as we were not the one who sent it (if we were, then our
        only_minors has already been handled locally)
        """
        sending_player = msg.content
        if sending_player != self.player_name:
            player = self.master.players[msg.content]
            player.only_minors = not player.only_minors

    def handle_start_game(self, msg):
        self.got_start_signal = True

    def receive_message(self):
        """
        Wait for a message from the server and return it. We assume that the
        server sends a pair of messages: a header that tells us how long the
        message is, and then the message itself.
        :return:
        """
        msg_length = self.client.recv(self.HEADER).decode(self.FORMAT)
        if msg_length:
            msg_length = int(msg_length)
            message = self.client.recv(msg_length).decode(self.FORMAT)
        else:
            message = ""
        print("[COMMS] Received: %s" % message)
        return Message.from_string(message)

    def send_game_input(self, raw_user_input):
        """
        Send the raw user input string, but also send the acting player's name
        and the current round. These are required for the server to correctly
        interpret the input.
        :return:
        """
        message_str = '%s|%s|%s' % (
            self.master.settings.player_names[self.master.player_idx],
            self.master.round,
            raw_user_input
        )
        self.send_message(Message("GAME_INPUT", message_str))

    def send_message(self, message):
        """
        Send a message pair. The first message is a header saying how long the
        second message is. The second message is the string we're actually
        trying to send.
        :param message:
        :return:
        """
        print("[COMMS] Sending: %s" % message.serialize())
        encoded_message = message.serialize().encode(self.FORMAT)
        msg_length = len(encoded_message)
        send_length = str(msg_length).encode(self.FORMAT)

        # Pad the send_length so it's 64 bytes
        send_length += b' ' * (self.HEADER - len(send_length))

        # When a client "sends", it goes right to the server that we originally
        # connected to. There's no need to specify a destination.
        self.client.send(send_length)
        self.client.send(encoded_message)

    def get_next_other_player_input(self):
        """
        Wait for the gaem_input_queue to be non-emtpy, and pop its leftmost
        :return:
        """
        while len(self.game_input_queue) == 0:
            time.sleep(0.1)
        return self.game_input_queue.popleft()

    def parse_intro_message(self, intro_message):
        """
        The intro message tells us our player number, the random seed, and
        other game settings
        :param intro_message:
        :return:
        """
        split_msg = intro_message.content.split('|')
        self.player_number = int(split_msg[0])
        self.n_connected = int(split_msg[1])
        self.is_re_connecting = (split_msg[2] == 'True')
        self.is_loading = (split_msg[3] == 'True')  # DOESNT WORK
        self.game_log.set_from_string(split_msg[4])
        self.settings = self.game_log.settings
        self.is_playback = len(self.game_log.flat_inputs) > 0

    def set_up_ConnectionResetError(self):
        """
        This set of lines makes it so that if we call self.client.close(), a
        ConnectionResetError will be sent to the server. For some reason,
        closing out of the pygame window was not causing the
        ConnectionResetError to be sent, and so the server wasn't recognizing
        that it should be trying to reconnect the player.
        https://stackoverflow.com/questions/
            6439790/sending-a-reset-in-tcp-ip-socket-connection/6440364#6440364
        :return:
        """
        l_onoff = 1
        l_linger = 0
        self.client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER,
                               struct.pack('ii', l_onoff, l_linger))

    def set_server_ip(self, ip):
        self.SERVER = ip

    def parse_and_update_player_names(self, msg):
        tokens = msg.content.split()
        is_player_name_msg = (len(tokens) > 0 and tokens[0] == "Players:")
        if is_player_name_msg:
            print("[SERVER]: %s" % msg.serialize())
            player_names = tokens[len(tokens)-1].strip(']...').strip('[').split(',')
            for (idx, name) in enumerate(player_names):
                self.settings.player_names[idx] = name
            self.game_log.settings = self.settings  # probably not necessary
            self.player_name = self.settings.player_names[self.player_number - 1]
        return is_player_name_msg

    def parse_and_update_n_connected(self, msg):
        tokens = msg.content.split()
        is_n_conn_msg = (len(tokens) > 0 and tokens[0] == "N")
        if is_n_conn_msg:
            print("[SERVER]: %s" % msg.serialize())
            self.n_connected = int(tokens[-1])
        return is_n_conn_msg

    def parse_and_update_player_number(self, msg):
        try:
            num = int(msg.content)
            self.player_number = num
            return True
        except:
            return False

    def send_only_minors_update(self, player_name):
        self.send_message(Message("MINORS_CHECKBOX", player_name))
