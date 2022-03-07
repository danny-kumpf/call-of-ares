from call_of_ares.misc.GameLog import GameLog
from call_of_ares.misc.Settings import Settings
import socket
import threading
from datetime import datetime
import os
import random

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
        self.DISCONNECT_MESSAGE = '!DISCONNECT'
        self.ADDR = (self.SERVER, self.PORT)
        self.GAME_START_MESSAGE = '\n[SERVER] All players connected! Starting game!'
        self.SAVED_GAME_DIR = 'server_game_logs'

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(self.ADDR)

        self.player_numbers = {}  # maps client address to player number
        self.client_names = {} # maps client address to player name
        self.currently_connected = set()  # set of client addresses
        self.n_connected = 0
        self.clients = []
        self.dced_player = None

        # Game-related things
        self.settings = Settings()
        self.settings.set_n_players(args.players)
        self.settings.timer_on = (args.timer is not None)
        self.settings.sec_per_turn = (90 if args.timer is None else args.timer)
        self.settings.increment = args.increment
        self.settings.shop_incr = args.grace
        print("[SEED no-load] %s" % self.settings.seed)

        self.input_log = GameLog(self.settings)
        time_str = self.settings.start_time.strftime('%Y_%m_%d_%H_%M_%S')
        self.save_name = os.path.join(self.SAVED_GAME_DIR,
                                      'game_log_%s.txt' % time_str)

        # This overwrites save_name, and settings if necessary
        self.is_loading = False
        if args.load is not None:
            self.is_loading = True
            self.load_game_log(args)

    def receive_message(self, client):
        """
        Wait for a message from the client and return it. We assume that the
        client sends a pair of messages: a header that tells us how long the
        message is, and then the message itself.
        :return:
        """
        header_msg = self.safe_recv(client, self.HEADER)
        if header_msg == self.DISCONNECT_MESSAGE:
            return header_msg

        if header_msg:
            msg_length = int(header_msg)
            message = self.safe_recv(client, msg_length)
        else:
            message = None

        return message

    def safe_recv(self, client, length):
        """
        Try to call the socket.recv function, but if the socket is disconnected,
        then just return the disconnect message instead
        :param client:
        :param length:
        :return:
        """
        try:
            msg = client.recv(length).decode(self.FORMAT)
        except ConnectionResetError:
            print('*** CONNECTION RESET ERROR ENCOUNTERED ***')
            msg = self.DISCONNECT_MESSAGE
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
        encoded_message = message.encode(self.FORMAT)
        msg_length = len(encoded_message)
        send_length = str(msg_length).encode(self.FORMAT)

        # Pad the send_length so it's 64 bytes
        send_length += b' ' * (self.HEADER - len(send_length))

        # We are sending this message to a particular client
        client.send(send_length)
        client.send(encoded_message)

    def start_player_thread_loop(self, client, client_addr):
        """
        After this function is called, we asssume that every message from the
        client will be a user input to the game (or the disconnect message).
        This dependency is maintained by the client code, which only ever sends
        user inputs to the server.
        :param client:
        :param client_addr:
        :return:
        """
        connected = True
        while connected:
            msg = self.receive_message(client)
            if msg is not None:
                if msg == self.DISCONNECT_MESSAGE:
                    connected = False
                else:
                    # The only thing the clients send to the server are inputs
                    # from the user. Add them to the server's log and send them
                    # out to all the other clients

                    player_name, rnd, user_input = self.parse_game_message(msg)
                    self.input_log.set_player(player_name)
                    self.input_log.set_round(rnd)
                    self.input_log.append_input(user_input)

                    self.send_all_except(user_input, client)
                    self.save_game_log()

                print(f'[RECV FROM {client_addr}] {msg}')

        self.disconnect_player(client, client_addr)

    def parse_game_message(self, message):
        """
        Return the player name, round, and raw user input parsed from the
        message
        """
        tokens = message.split("|")
        return tokens[0], int(tokens[1]), tokens[2]

    def start(self):
        self.server.listen()
        print('[LISTENING] Server is accepting new player connections'
              f' on {self.SERVER}')
        self.wait_for_players()
        if not self.is_loading:
            self.send_randomized_player_numbers()
        self.send_player_names()
        self.send_all(self.GAME_START_MESSAGE)

    def wait_for_players(self):
        """
        This is the initial function that waits for players at the start of
        the game. It's only called by the main thread.
        :return:
        """
        print('[WAITING FOR PLAYERS]')
        while self.n_connected < self.settings.n_players:
            client, client_addr = self.server.accept()
            self.connect_player(client, client_addr)

            thread = threading.Thread(target=self.start_player_thread_loop,
                                      args=(client, client_addr))
            thread.start()

            # self.send_all('\n[SERVER] Waiting for players. Connected: %i/%i [%s]...'
            #               % (self.n_connected, self.settings.n_players,
            #                  ','.join(self.player_names)))

            print(f'[NEW THREAD] {client_addr} connected.')
            print('[N THREADS] %i' % (threading.active_count()))

        print('[ALL PLAYERS CONNECTED] Server is no longer accepting'
              ' connections')

    def send_randomized_player_numbers(self):
        """
        Randomize the player numbers for each player and send them out to the
        clients (this decides who's player 1, 2, 3, etc)
        :return:
        """
        player_nums = [i for i in range(1, self.settings.n_players+1)]
        random.shuffle(player_nums)
        client_addrs = list(self.player_numbers.keys())

        # Assign each client a random player number
        for idx in range(self.settings.n_players):
            num = player_nums[idx]
            self.player_numbers[client_addrs[idx]] = num

        # Ensure the order of names in the player list matches the player-num
        # order of clients
        for p_num in range(1, self.settings.n_players+1):
            client_who_is_this_num = next(addr for addr in self.player_numbers
                                          if self.player_numbers[addr] == p_num)
            self.settings.player_names[p_num - 1] = self.client_names[client_who_is_this_num]

        # Send the clients their player numbers
        for idx in range(len(client_addrs)):
            self.send_message(
                str(self.player_numbers[client_addrs[idx]]), self.clients[idx])

    def send_player_names(self):
        """
        Before starting the game, tell every client what each player's name is
        TODO: maybe do this when the clients connect, instead? As part of the
              intro msg for new clients, and part of the "new player connected"
              msg for existing clients?
        """
        self.send_all("Players: %s" % ','.join(self.settings.player_names))

    def restore_connection(self):
        print('[WAITING FOR D/C PLAYER]')
        while self.dced_player is not None:
            client, client_addr = self.server.accept()

            # We just kinda assume this is the same player who DC'ed for now
            self.connect_player(client, client_addr, re_connect=True)
            self.send_message(self.GAME_START_MESSAGE, client)
            self.dced_player = None
            self.start_player_thread_loop(client, client_addr)

    def connect_player(self, client, client_addr, re_connect=False):
        self.n_connected += 1
        self.clients.append(client)
        if not re_connect:
            # First time connections
            self.player_numbers[client_addr] = self.n_connected
        else:
            # Re-connect after D/C
            self.player_numbers[client_addr] = self.dced_player
        self.send_player_info(client, client_addr, re_connect)

        if not re_connect:
            if not self.is_loading:
                # Standard case. Need to get the player name from the client,
                # then send this info out to all clients.
                name = self.receive_message(client)
                name = self.make_name_unique(name)
                self.set_player_name(self.n_connected, name, client_addr)
            self.send_all_except("N Connected Players: %i" % self.n_connected, client)

        # elif not re_connect and self.is_loading:
        #     # If we're loading, then we don't need to futz with player names
        #     # at all. But we still do need to tell all clients that someone new
        #     # has connected
        #     self.send_all_except("N Connected Players: %i" % self.n_connected, client)
        # elif re_connect:
        #     # If we're re-connecting this client, we don't need any info from
        #     # it, and we don't need to send anything. Settings has everything
        #     # it needs.
        #     pass

        print('[CONNECTED PLAYERS] %i' % self.n_connected)

    def make_name_unique(self, name):
        i = 2
        while name in self.settings.player_names:
            if not (name + str(i) in self.settings.player_names):
                name += str(i)
            i += 1
        return name

    def disconnect_player(self, client, client_addr):
        print('[DISCONNECT] Client has disconnected')
        if self.dced_player is not None:
            raise Exception('Cant handle more than one D/C at a time')
        self.dced_player = self.player_numbers[client_addr]
        self.n_connected -= 1
        client.close()
        self.clients.remove(client)
        self.restore_connection()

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

    def send_player_info(self, client, client_addr, re_connect):
        """
        When a player first connects, send their client the info it needs
        :param client:
        :return:
        """
        print('[SENDING PLAYER INFO]')

        message_list = [str(self.player_numbers[client_addr]),
                        str(self.n_connected),
                        str(re_connect),
                        str(self.is_loading),
                        str(self.input_log)]

        message = '|'.join(message_list)
        self.send_message(message, client)

    def save_game_log(self):
        if not os.path.isdir(self.SAVED_GAME_DIR):
            os.mkdir(self.SAVED_GAME_DIR)
        self.input_log.write_to_file(self.save_name)

    def load_game_log(self, args):
        file_name = args.load if '.txt' in args.load else '%s.txt' % args.load
        self.save_name = os.path.join(self.SAVED_GAME_DIR, file_name)
        self.input_log.read_from_file(self.save_name)
        self.settings = self.input_log.settings

    def set_player_name(self, player_n, name, client_addr):
        self.client_names[client_addr] = name
        self.settings.player_names[player_n - 1] = name
        self.input_log.settings = self.settings  # probably not necessary
