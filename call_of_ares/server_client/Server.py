import socket
import threading
from datetime import datetime
import sys
import os
import argparse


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
        self.currently_connected = set()  # set of client addresses
        self.n_connected = 0
        self.clients = []
        self.dced_player = None

        # Game-related things
        self.input_log = []
        self.input_idx = -1
        self.start_time = datetime.now()
        self.seed = self.start_time.timestamp()
        time_str = self.start_time.strftime('%Y_%m_%d_%H_%M_%S')
        self.save_name = os.path.join(self.SAVED_GAME_DIR,
                                      'game_log_%s.txt' % time_str)

        self.n_players = 4 if args.num_players is None else args.num_players
        self.turn_timer = args.timer

        # This overwrites save_name, seed, and input log if necessary
        if args.load is not None:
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
                    self.input_log.append(msg)
                    self.input_idx += 1
                    self.send_all_except(self.get_log_message(), client)
                    self.save_input_log()

                print(f'[RECV FROM {client_addr}] {msg}')

        self.disconnect_player(client, client_addr)

    def start(self):
        self.server.listen()
        print('[LISTENING] Server is accepting new player connections'
              f' on {self.SERVER}')
        self.wait_for_players()
        self.send_all(self.GAME_START_MESSAGE)

    def wait_for_players(self):
        """
        This is the initial function that waits for players at the start of
        the game. It's only called by the main thread.
        :return:
        """
        print('[WAITING FOR PLAYERS]')
        while self.n_connected < self.n_players:
            client, client_addr = self.server.accept()
            self.connect_player(client, client_addr)

            thread = threading.Thread(target=self.start_player_thread_loop,
                                      args=(client, client_addr))
            thread.start()

            self.send_all('\n[SERVER] Waiting for players. Connected: %i/%i ...'
                          % (self.n_connected, self.n_players))

            print(f'[NEW THREAD] {client_addr} connected.')
            print('[N THREADS] %i' % (threading.active_count()))

        print('[ALL PLAYERS CONNECTED] Server is no longer accepting'
              ' connections')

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
        self.send_player_info(client, client_addr)
        print('[CONNECTED PLAYERS] %i' % self.n_connected)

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

    def send_player_info(self, client, client_addr):
        """
        When a player first connects, send their client the info it needs
        :param client:
        :return:
        """
        print('[SENDING PLAYER INFO]')

        # Always send these
        message_list = [str(self.player_numbers[client_addr]),
                        str(self.seed),
                        str(self.n_players),
                        str(self.turn_timer)]

        if len(self.input_log) > 0:
            # The game is in progress and we're connecting a player. We need
            # to send them the input log
            message_list.append(','.join(self.input_log))

        message = '|'.join(message_list)
        self.send_message(message, client)

    def get_log_message(self):
        return '%i,%s' % (self.input_idx, self.input_log[self.input_idx])

    def save_input_log(self):
        if not os.path.isdir(self.SAVED_GAME_DIR):
            os.mkdir(self.SAVED_GAME_DIR)
        f = open(self.save_name, 'w')
        write_str = 'Seed: %s\n%s' % (self.seed, ','.join(self.input_log))
        f.write(write_str)
        f.close()

    def load_game_log(self, args):
        file_name = args.load if '.txt' in args.load else '%s.txt' % args.load
        self.save_name = os.path.join(self.SAVED_GAME_DIR, file_name)
        f = open(self.save_name, 'r')
        lines = f.readlines()
        f.close()
        self.seed = float(lines[0].split()[1])
        self.input_log = lines[1].split(',')
        self.input_idx = len(self.input_log) - 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Start Call of Ares Server')
    parser.add_argument(
        '--load',
        metavar='<file>',
        type=str,
        help='Load the game log with the given file name (from server_game_logs'
             ' directory). All newly-connecting players will load the game.')
    parser.add_argument(
        '--timer',
        metavar='<float>',
        type=float,
        help='Set the turn timer to this number of seconds.')
    parser.add_argument(
        '--num-players',
        metavar='<int>',
        type=int,
        help='Set the number of players (3 [NOT SUPPORTED] or 4)')
    args = parser.parse_args()
    parser.print_help()

    s = Server(args)
    s.start()
