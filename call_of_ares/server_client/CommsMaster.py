import socket


class CommsMaster:
    """
    This class handles all socket communication with the server.
    """

    def __init__(self, master):
        self.master = master

        # Server constants
        self.HEADER = 64
        self.PORT = 5050
        self.FORMAT = 'utf-8'
        self.DISCONNECT_MESSAGE = '!DISCONNECT'
        self.SERVER = "192.168.1.183"
        self.ADDR = (self.SERVER, self.PORT)
        self.GAME_START_MESSAGE = '\n[SERVER] All players connected! Starting game!'

        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        # May need more than this. Like a try except for running in singleplayer
        # mode? Not sure yet. TODO: decide how first-time connection happens
        try:
            self.client.connect(self.ADDR)
            intro_msg = self.receive_message()
            player_num, seed = self.parse_intro_message(intro_msg)
            return 'MULTIPLAYER', player_num, seed
        except ConnectionRefusedError:
            return 'SINGLEPLAYER', None, None

    def get_input(self, idx):
        """
        Wait until the server sends us the value of the input_log at index idx
        :param idx:
        :return:
        """
        pass
        # dont_have_input = True
        # while dont_have_input:
        #     message = self.receive_message()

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

    def get_other_player_input(self):
        """
        Given a message from the server, figure out whether it's a valid
        user input and log index. If it is, return it; otherwise, return None
        :return:
        """
        message = self.receive_message().split(',')
        input_idx = int(message[0])
        raw_input = message[1]
        return raw_input

    def wait_for_players(self):
        """
        Wait for the GAME START signal from the server
        :return:
        """
        message = ''
        while message != self.GAME_START_MESSAGE:
            message = self.receive_message()
            self.master.ui.display_server_message(message)

    def parse_intro_message(self, intro_message):
        """
        The intro message tells us our player number and the random seed
        :param intro_message:
        :return:
        """
        split_msg = intro_message.split(',')
        player_num = int(split_msg[0])
        seed = float(split_msg[1])
        return player_num, seed

