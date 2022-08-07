from call_of_ares.misc.GameLog import GameLog
from call_of_ares.misc.Settings import Settings
from call_of_ares.server_client.Message import Message
import socket
import threading
from datetime import datetime
import os
import random


class Client:
    def __init__(self, sockt, address, n=None, name=None):
        self.address = address
        self.socket = sockt
        self.player_number = n
        self.name = name


class Server:
    """
    This class is the server that forwards other users' inputs to the clients
    """

    def __init__(self, args):
        # Server constants
        self.SERVER = socket.gethostbyname(socket.gethostname())
        self.HEADER = 64
        self.PORT = 62714
        self.FORMAT = 'utf-8'
        self.DISCONNECT_MESSAGE = Message("DISCONNECT", "Client disconnected")
        self.ADDR = (self.SERVER, self.PORT)
        self.GAME_START_MESSAGE = Message(
            "GAME_START", "All players connected! Starting game!")
        self.SAVED_GAME_DIR = 'server_game_logs'

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(self.ADDR)

        self.clients = []
        self.dced_player_num = None

        # Game-related things
        self.settings = Settings()
        self.settings.set_n_players(args.players)
        self.settings.timer_on = (args.timer is not None)
        self.settings.sec_per_turn = (90 if args.timer is None else args.timer)
        self.settings.increment = args.increment
        self.settings.shop_incr = args.grace
        print("[SEED no-load] %s" % self.settings.seed)

        self.game_log = GameLog(self.settings)
        time_str = self.settings.start_time.strftime('%Y_%m_%d_%H_%M_%S')
        self.save_name = os.path.join(self.SAVED_GAME_DIR,
                                      'game_log_%s.txt' % time_str)

        # This overwrites save_name, and settings if necessary
        self.is_loading = False
        if args.load is not None:
            self.is_loading = True
            self.load_game_log(args)

        # Whether or not to randomize the player order
        self.randomize_order = args.randomize

        self.on_receive_functions = {
            "GAME_INPUT": self.handle_game_input,
            "MINORS_CHECKBOX": self.handle_minors_checkbox,
        }

    def n_connected(self):
        return len(self.clients)

    def start(self):
        self.server.listen()
        print('[LISTENING] Server is accepting new player connections'
              f' on {self.SERVER}')
        self.wait_for_players()
        if self.randomize_order and not self.is_loading:
            self.randomize_client_order()
        self.send_player_names()
        self.send_all(self.GAME_START_MESSAGE)

    def wait_for_players(self):
        """
        This is the initial function that waits for players at the start of
        the game. It's only called by the main thread.
        :return:
        """
        print('[WAITING FOR PLAYERS]')
        while self.n_connected() < self.settings.n_players:
            client_socket, client_addr = self.server.accept()
            client = Client(client_socket, client_addr)
            self.set_up_and_add_client(client)

            thread = threading.Thread(target=self.start_player_thread_loop,
                                      args=(client,))
            thread.start()

            # self.send_all('\n[SERVER] Waiting for players. Connected: %i/%i [%s]...'
            #               % (self.n_connected(), self.settings.n_players,
            #                  ','.join(self.player_names)))

            print(f'[NEW THREAD] {client_addr} connected.')
            print('[N THREADS] %i' % (threading.active_count()))

        print('[ALL PLAYERS CONNECTED] Server is no longer accepting'
              ' connections')

    def set_up_and_add_client(self, client, re_connect=False):
        self.clients.append(client)

        # Set the client's player number
        if not re_connect:
            # First time connections
            client.player_number = self.n_connected()
        else:
            # Re-connect after D/C
            client.player_number = self.dced_player_num

        # Give the client various info that it needs
        self.send_player_info(client, re_connect)

        # Set the client's name
        if not re_connect and not self.is_loading:
            # Standard case. Need to get the player name from the client
            name_msg = self.receive_message(client)
            name = self.make_name_unique(name_msg.content)
            self.set_player_name(client, name)
        else:
            # re-connecting OR loading; set name from settings
            client.name = self.settings.player_names[client.player_number - 1]

        # Alert other clients that there's been a new connection
        if not re_connect:
            self.send_all_except(
                Message("N_CONNECTED", str(self.n_connected())), client)

        print('[CONNECTED PLAYERS] %i' % self.n_connected())

    def start_player_thread_loop(self, client):
        """
        After this function is called, we asssume that every message from the
        client will be a user input to the game (or the disconnect message).
        This dependency is maintained by the client code, which only ever sends
        user inputs to the server.
        :param client:
        :return:
        """
        connected = True
        while connected:
            msg = self.receive_message(client)
            if msg is None:
                continue

            if msg == self.DISCONNECT_MESSAGE:
                connected = False
            else:
                # The only thing the clients send to the server are inputs
                # from the user. Add them to the server's log and send them
                # out to all the other clients
                self.handle_message(msg)

                print(f'[RECV FROM {client.address}] {msg.serialize()}')

        self.disconnect_player(client)

    def handle_message(self, message):
        """
        Given a client message, call whatever function we've designated should
        be called when we receive this type of message. (Some types do not
        require any function to be called)
        """
        if message.type in self.on_receive_functions:
            self.on_receive_functions[message.type](message)

    def handle_game_input(self, message):
        player_name, rnd, user_input = self.parse_game_message(message)
        self.game_log.set_player(player_name)
        self.game_log.set_round(rnd)
        self.game_log.append_input(user_input)
        self.save_game_log()
        self.send_all(message)

    def handle_minors_checkbox(self, message):
        """
        Forward the message to all clients to inform them that one of the
        players has checked their "Always take MINOR rewards" box. Also append
        to the game log.
        """
        tokens = message.content.split("|")
        name = tokens[0]
        rnd = int(tokens[1])
        self.game_log.set_player(name) # WRONG
        self.game_log.set_round(rnd)   # WRONG
        self.game_log.append_input(message.serialize())
        self.save_game_log()
        self.send_all(message)

    def randomize_client_order(self):
        """
        Randomize the order of players (ie, clients) and send this info out to
        each client
        :return:
        """
        random.shuffle(self.clients)
        for (idx, client) in enumerate(self.clients):
            client.player_number = idx + 1
            self.settings.player_names[idx] = client.name
            self.send_message(
                Message("PLAYER_NUMBER", str(client.player_number)), client)

    def send_player_names(self):
        """
        Before starting the game, tell every client what each player's name is
        """
        self.send_all(
            Message("PLAYER_NAMES",
                    "Players: %s" % ','.join(self.settings.player_names))
        )

    def receive_message(self, client):
        """
        Wait for a message from the client and return it. We assume that the
        client sends a pair of messages: a header that tells us how long the
        message is, and then the message itself.
        :return:
        """
        header_msg = self.safe_recv(client.socket, self.HEADER)
        if header_msg == self.DISCONNECT_MESSAGE.content:
            return self.DISCONNECT_MESSAGE

        if header_msg:
            msg_length = int(header_msg)
            serialized_msg = self.safe_recv(client.socket, msg_length)
        else:
            serialized_msg = ""

        return Message.from_string(serialized_msg)

    def safe_recv(self, client_socket, length):
        """
        Try to call the socket.recv function, but if the socket is disconnected,
        then just return the disconnect message instead
        :param client_socket:
        :param length:
        :return:
        """
        try:
            msg = client_socket.recv(length).decode(self.FORMAT)
        except ConnectionResetError:
            print('*** CONNECTION RESET ERROR ENCOUNTERED ***')
            msg = self.DISCONNECT_MESSAGE.content
        return msg

    def send_message(self, message, client):
        """
        Send a message pair. The first message is a header saying how long the
        second message is. The second message is the string we're actually
        trying to send.
        :param message:
        :param client:
        :return:
        """
        encoded_message = message.serialize().encode(self.FORMAT)
        msg_length = len(encoded_message)
        send_length = str(msg_length).encode(self.FORMAT)

        # Pad the send_length so it's 64 bytes
        send_length += b' ' * (self.HEADER - len(send_length))

        # We are sending this message to a particular client
        client.socket.send(send_length)
        client.socket.send(encoded_message)

    def parse_game_message(self, msg):
        """
        Return the player name, round, and raw user input parsed from the
        message
        """
        tokens = msg.content.split("|")
        return tokens[0], int(tokens[1]), tokens[2]

    def disconnect_player(self, client):
        print('[DISCONNECT] Client has disconnected')
        if self.dced_player_num is not None:
            raise Exception('Cant handle more than one D/C at a time')
        self.dced_player_num = client.player_number
        client.socket.close()
        self.clients.remove(client)
        self.restore_connection()

    def restore_connection(self):
        print('[WAITING FOR D/C PLAYER]')
        while self.dced_player_num is not None:
            client_socket, client_addr = self.server.accept()
            client = Client(client_socket, client_addr)

            # We just kinda assume this is the same player who DC'ed for now
            self.set_up_and_add_client(client, re_connect=True)
            self.send_message(self.GAME_START_MESSAGE, client)
            self.dced_player_num = None
            self.start_player_thread_loop(client)

    def make_name_unique(self, name):
        i = 2
        while name in self.settings.player_names:
            if not (name + str(i) in self.settings.player_names):
                name += str(i)
            i += 1
        return name

    def send_all(self, message):
        """
        Send the same message to every client
        :return:
        """
        for client in self.clients:
            self.send_message(message, client)

    def send_all_except(self, message, excluded_client):
        """
        send the same message to all clients except the indicated one
        :param message:
        :return:
        """
        for client in self.clients:
            if client is not excluded_client:
                self.send_message(message, client)

    def send_player_info(self, client, re_connect):
        """
        When a player first connects, send their client the info it needs
        :param client:
        :return:
        """
        print('[SENDING PLAYER INFO]')

        # NOTE: game log may contain "|" chars, so it MUST go last on this list
        message_list = [str(client.player_number),
                        str(self.n_connected()),
                        str(re_connect),
                        str(self.is_loading),
                        str(self.game_log)]

        self.send_message(
            Message("FIRST_TIME_CONNECT", '|'.join(message_list)), client)

    def save_game_log(self):
        if not os.path.isdir(self.SAVED_GAME_DIR):
            os.mkdir(self.SAVED_GAME_DIR)
        self.game_log.write_to_file(self.save_name)

    def load_game_log(self, args):
        file_name = args.load if '.txt' in args.load else '%s.txt' % args.load
        self.save_name = os.path.join(self.SAVED_GAME_DIR, file_name)
        self.game_log.read_from_file(self.save_name)
        self.settings = self.game_log.settings

    def set_player_name(self, client, name):
        client.name = name
        self.settings.player_names[client.player_number - 1] = name
        self.game_log.settings = self.settings  # probably not necessary
