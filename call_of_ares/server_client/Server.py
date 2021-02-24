import socket
import threading
from datetime import datetime


class Server:
    """
    This class handles all socket communication with the server.
    """

    def __init__(self):
        # Server constants
        self.HEADER = 64
        self.PORT = 5050
        self.FORMAT = 'utf-8'
        self.DISCONNECT_MESSAGE = '!DISCONNECT'
        self.SERVER = "192.168.1.183"
        self.ADDR = (self.SERVER, self.PORT)
        self.GAME_START_MESSAGE = '\n[SERVER] All players connected! Starting game!'

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(self.ADDR)

        self.n_players = 0
        self.clients = []
        self.input_log = []
        self.input_idx = -1

        self.seed = datetime.now().timestamp()

    def receive_message(self, client):
        """
        Wait for a message from the client and return it. We assume that the
        client sends a pair of messages: a header that tells us how long the
        message is, and then the message itself.
        :return:
        """
        msg_length = self.safe_recv(client, self.HEADER).decode(self.FORMAT)
        if msg_length:
            msg_length = int(msg_length)
            message = self.safe_recv(client, msg_length).decode(self.FORMAT)
        else:
            message = None
        return message

    def safe_recv(self, client, length):
        try:
            msg = client.recv(length)
        except ConnectionResetError:
            msg = b''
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

    def accept_new_client(self, client, client_addr):
        print(f'[NEW CONNECTION] {client_addr} connected.')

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

                print(f'[RECV FROM {client_addr}] {msg}')

        client.close()
        self.n_players -= 1

    def start(self):
        self.server.listen()
        print('[LISTENING] Server is accepting new player connections'
              f' on {self.SERVER}')
        while self.n_players < 4:
            client, client_addr = self.server.accept()
            self.clients.append(client)
            self.send_player_info(client)

            thread = threading.Thread(target=self.accept_new_client,
                                      args=(client, client_addr))
            thread.start()
            self.n_players += 1
            self.send_all('\n[SERVER] Waiting for players. Connected: %i/4 ...'
                          % self.n_players)

            print('[CONNECTED PLAYERS] %i' % self.n_players)

        print('[ALL PLAYERS CONNECTED] Server is no longer accepting'
              ' connections')

        self.send_all(self.GAME_START_MESSAGE)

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

    def send_player_info(self, client):
        """
        When a player first connects, send their client the info it needs
        :param client:
        :return:
        """
        message = '%s,%s' % (self.n_players + 1, self.seed)
        self.send_message(message, client)

    def get_log_message(self):
        return '%i,%s' % (self.input_idx, self.input_log[self.input_idx])




if __name__ == '__main__':
    s = Server()
    s.start()
