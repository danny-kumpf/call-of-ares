import socket
import threading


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

        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(self.ADDR)

    def receive_message(self, client):
        """
        Wait for a message from the client and return it. We assume that the
        client sends a pair of messages: a header that tells us how long the
        message is, and then the message itself.
        :return:
        """
        msg_length = client.recv(self.HEADER).decode(self.FORMAT)
        if msg_length:
            msg_length = int(msg_length)
            message = client.recv(msg_length).decode(self.FORMAT)
        else:
            message = None
        return message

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

                print(f'[RECV FROM {client_addr}] {msg}')
                #self.send_message('Message received notification 1', client)
                #self.send_message('Message received notification 2', client)

        client.close()

    def start(self):
        self.server.listen()
        print(f'[LISTENING] Server is listening on {self.SERVER}')
        while True:
            client, client_addr = self.server.accept()
            thread = threading.Thread(target=self.accept_new_client,
                                      args=(client, client_addr))
            thread.start()
            print('[ACTIVE CONNECTIONS] %i' % (threading.activeCount() - 1))


if __name__ == '__main__':
    s = Server()
    s.start()
