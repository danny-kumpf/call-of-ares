from call_of_ares.misc.Settings import Settings
from datetime import datetime


class GameLog:
    """
    Stores all info needed to save and load a game of Call of Ares
    """
    def __init__(self, settings):
        self.settings = settings

        # Keys are round and player name. Value is list of inputs for that
        # player, for that round.
        self.inputs = {}  # dict[int:dict[str:List[str]]
        self.round = 0
        self.acting_player = ""

        # Just the raw inputs with no player/round metadata
        self.flat_inputs = []

        # The index of flat_inputs that is the first input during turn 1 of
        # the actual game; ie, after the draft and hero placements
        self.round_1_start_idx = 0

    def write_to_file(self, file_path):
        f = open(file_path, 'w')
        f.write(str(self))
        f.close()

    def set_from_string(self, log_string):
        lines = log_string.split("\n")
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

        self.reset_inputs()

        if len(lines) > 6:
            # Read in round 0; only goes into flat inputs
            self.flat_inputs = lines[6].split(',')

        # Read in the game rounds
        for ldx in range(7, len(lines)):
            tokens = lines[ldx].split()
            if tokens[0] == "ROUND":
                self.set_round(int(tokens[1]))
            else:
                self.set_player(tokens[0])
                for raw_input in tokens[1].split(","):
                    self.append_input(raw_input)

    def read_from_file(self, file_path):
        f = open(file_path, 'r')
        full_str = f.read()
        f.close()
        self.set_from_string(full_str)

    def reset_inputs(self):
        self.inputs = {}
        self.flat_inputs = []
        self.round_1_start_idx = 0
        self.round = 0
        self.acting_player = ""

    def append_input(self, input):
        # Note: round == 0 for the pre-game stuff like drafting and hero placing
        #       For those, we only append to flat_inputs
        if self.round > 0:
            if self.round not in self.inputs:
                self.inputs[self.round] = {}
            if self.acting_player not in self.inputs[self.round]:
                self.inputs[self.round][self.acting_player] = []
            self.inputs[self.round][self.acting_player].append(input)
        self.flat_inputs.append(input)

    def set_player(self, player_name):
        self.acting_player = player_name

    def set_round(self, rnd):
        if rnd == 1 and self.round == 0:
            self.round_1_start_idx = len(self.flat_inputs)
        self.round = rnd

    def at(self, idx):
        """
        Return the input at this index in self.flat_inputs. Used to read each
        input sequentially in playback mode.
        """
        return self.flat_inputs[idx]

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

        lines.append("ROUND 0")
        if len(self.flat_inputs) > 0:
            lines.append(",".join(self.flat_inputs[0:self.round_1_start_idx]))

            for rnd in self.inputs:
                lines.append("ROUND %i" % rnd)
                for plr in self.inputs[rnd]:
                    lines.append("%s %s" % (plr, ",".join(self.inputs[rnd][plr])))

        return "\n".join(lines)


if __name__ == "__main__":
    log = GameLog()
    log.settings.timer_on = True
    log.settings.n_players = 4
    log.settings.p1_name = "PLAYER_YO"
    log.settings.sec_per_turn = 55.0
    log.settings.shop_incr = 3.0
    log.write_to_file("test_input_log.txt")

    log2 = GameLog()
    log2.read_from_file("test_input_log.txt")

    assert(str(log) == str(log2))
