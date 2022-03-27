class Message:
    """
    Class to represent a message that is passed between the server and client.
    The message has a type, which is picked from the class's VALID_TYPES, and
    a "content", which is the string representation of the message itself.
    Each message type is expected to have a certain format for its content, but
    this expectation is not really documented anywhere.
    """

    VALID_TYPES = ["GAME_INPUT", "MINORS_CHECKBOX", "PLAYER_NUMBER",
                   "PLAYER_NAMES", "GAME_START", "CLIENT_NAME",
                   "FIRST_TIME_CONNECT", "DISCONNECT", "NONE", "N_CONNECTED"]

    def __init__(self, type="NONE", content=""):
        if type not in self.VALID_TYPES:
            raise TypeError("Message type not valid: %s" % type)
        self.type = type
        self.content = content

    def serialize(self):
        return "%s|%s" % (self.type, self.content)

    @classmethod
    def from_string(cls, string):
        tokens = string.split("|")
        if len(tokens) == 0:
            return cls()
        msg_type = tokens.pop(0)
        msg_contents = "|".join(tokens)
        return cls(msg_type, msg_contents)

    def __eq__(self, other):
        return self.type == other.type and self.content == other.content