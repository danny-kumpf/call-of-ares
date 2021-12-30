from call_of_ares.misc.Settings import Settings
import socket
import struct


class CommsMaster:
    """
    This class handles all socket communication with the server.
    """

    #def __init__(self, master, ip=None):
    def __init__(self, ip=None):
        #self.master = master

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
        self.DISCONNECT_MESSAGE = '!DISCONNECT'

        self.ADDR = (self.SERVER, self.PORT)
        self.GAME_START_MESSAGE = '\n[SERVER] All players connected! Starting game!'

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Game options
        self.turn_timer = None
        self.increment = None
        self.grace_period = None
        self.n_players = None

        # For loading from the server
        self.log_name = None
        self.seed = None
        self.input_log = None
        self.player_number = None

    def reset_socket(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self, singleplayer=False):
        if singleplayer:
            return 'SINGLEPLAYER'
        try:
            self.client.settimeout(2)
            self.client.connect(self.ADDR)
            self.set_up_ConnectionResetError()
            self.client.settimeout(None)
            intro_msg = self.receive_message()
            self.parse_intro_message(intro_msg)
            return 'MULTIPLAYER'
        except (ConnectionRefusedError, socket.timeout):
            self.reset_socket()
            return 'SINGLEPLAYER'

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
            message = None
        return message

    def send_message(self, message):
        """
        Send a message pair. The first message is a header saying how long the
        second message is. The second message is the string we're actually
        trying to send.
        :param message:
        :return:
        """
        encoded_message = message.encode(self.FORMAT)
        msg_length = len(encoded_message)
        send_length = str(msg_length).encode(self.FORMAT)

        # Pad the send_length so it's 64 bytes
        send_length += b' ' * (self.HEADER - len(send_length))

        # When a client "sends", it goes right to the server that we originally
        # connected to. There's no need to specify a destination.
        self.client.send(send_length)
        self.client.send(encoded_message)

    def get_other_player_input(self, mutable):
        """
        Given a message from the server, figure out whether it's a valid
        user input and log index. If it is, return it; otherwise, return None
        :return:
        """
        message = self.receive_message().split(',')
        input_idx = int(message[0])
        raw_input = message[1]
        mutable[0] = raw_input
        return raw_input

    def wait_for_players(self):
        """
        Wait for the GAME START signal from the server
        :return:
        """
        message = ''
        while message != self.GAME_START_MESSAGE:
            message = self.receive_message()
            #self.master.ui.display_server_message(message)

    def parse_intro_message(self, intro_message):
        """
        The intro message tells us our player number, the random seed, and
        other game settings
        :param intro_message:
        :return:
        """
        split_msg = intro_message.split('|')
        self.player_number = int(split_msg[0])
        self.seed = float(split_msg[1])
        self.n_players = int(split_msg[2])
        self.turn_timer = None if split_msg[3] == 'None' else float(split_msg[3])
        self.increment = float(split_msg[4])
        self.grace_period = float(split_msg[5])

        if len(split_msg) > 6:
            # We were given an input log to load
            self.input_log = split_msg[-1].split(',')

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

