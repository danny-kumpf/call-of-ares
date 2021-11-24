from call_of_ares.misc.Settings import Settings
from datetime import datetime


class InputLog:
    """
    Stores all info needed to save and load a game of Call of Ares
    """
    def __init__(self):
        self.settings = Settings()
        self.inputs = []

    def write_to_file(self, file_path):
        f = open(file_path, 'w')
        f.write(str(self))
        f.close()

    def read_from_file(self, file_path):
        f = open(file_path, 'r')
        lines = f.readlines()
        f.close()
        lines = [ln.strip("\n") for ln in lines]

        self.settings = Settings()
        self.settings.start_time = datetime.strptime(
            lines[0][6:], "%Y-%m-%d %H:%M:%S.%f")
        self.settings.seed = float(lines[1].split()[-1])
        self.settings.n_players = int(lines[2].split()[-1])
        players = lines[3].split()
        self.settings.p1_name = players[1].strip(",")
        self.settings.p2_name = players[2].strip(",")
        self.settings.p3_name = players[3].strip(",")
        if self.settings.n_players > 3:
            self.settings.p4_name = players[4].strip(",")
        timer_tokens = lines[4].split()
        self.settings.timer_on = not (timer_tokens[1] == "OFF")
        if self.settings.timer_on:
            self.settings.sec_per_turn = float(timer_tokens[3].strip(";"))
            self.settings.increment = float(timer_tokens[5].strip(";"))
            self.settings.shop_incr = float(timer_tokens[8])

    def append_input(self, input):
        pass

    def next_turn(self):
        pass

    def __str__(self):
        lines = list()
        lines.append("Date: %s" % self.settings.start_time)
        lines.append("Seed: %s" % self.settings.seed)
        lines.append("N_Players: %i" % self.settings.n_players)
        player_names = [self.settings.p1_name,
                        self.settings.p2_name,
                        self.settings.p3_name]
        if self.settings.n_players > 3:
            player_names.append(self.settings.p4_name)
        lines.append("Players: %s" % ", ".join(player_names))
        if self.settings.timer_on:
            timer_str = (
                    "ON; Sec/Turn: %.2f; Increment: %.2f; Shop Increment: %.2f"
                    % (self.settings.sec_per_turn,
                       self.settings.increment,
                       self.settings.shop_incr))
        else:
            timer_str = "OFF"
        lines.append("Timer: %s" % timer_str)
        return "\n".join(lines)


class Input:
    """
    Struct represnting a single user input. Has a unix timestamp and value.
    """
    def __init__(self):
        timestamp = 0
        value = ""


if __name__ == "__main__":
    log = InputLog()
    log.settings.timer_on = True
    log.settings.n_players = 4
    log.settings.p1_name = "PLAYER_YO"
    log.settings.sec_per_turn = 55.0
    log.settings.shop_incr = 3.0
    log.write_to_file("test_input_log.txt")

    log2 = InputLog()
    log2.read_from_file("test_input_log.txt")

    assert(str(log) == str(log2))
