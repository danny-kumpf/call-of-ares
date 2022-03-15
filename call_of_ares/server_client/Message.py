class Message:  # TODO: currently unused
    VALID_TYPES = ["GAME_INPUT", "MINORS_ONLY",
                   "PLAYER_NUMBER", "PLAYER_NAMES", "SETTINGS"]

    def __init__(self, type="NONE", content=""):
        self.type = type
        self.content = content

    def serialize(self):
        return "%s|%s" % (self.type, self.content)

    @classmethod
    def from_string(cls, string):
        tokens = string.split("|")
        if len(tokens) == 0:
            return cls()
        if tokens[0] not in Message.VALID_TYPES:
            return cls()
        msg_type = tokens.pop(0)
        msg_contents = tokens
        return cls(msg_type, msg_contents)

    def __eq__(self, other):
        return self.type == other.type and self.content == other.content