from datetime import datetime


class Settings:
    """
    All of the settings you need for a singleplayer game.
    This object does NOT handle the distinction between SP and MP, or between
    LIVE mode and PLAYBACK mode
    """
    def __init__(self):
        self.n_players = 3
        self.timer_on = False
        self.sec_per_turn = 90
        self.increment = 3
        self.shop_incr = 10
        self.p1_name = "Player1"
        self.p2_name = "Player2"
        self.p3_name = "Player3"
        self.p4_name = "Player4"
        self.start_time = datetime.now()
        self.seed = self.start_time.timestamp()

    def to_arg_list(self):
        arg_list = [
            "--singleplayer",
            "--players", str(self.n_players),
            "--p1_name", self.p1_name,
            "--p2_name", self.p2_name,
            "--p3_name", self.p3_name,
            "--p4_name", self.p4_name
        ]
        if self.timer_on:
            arg_list.append("--timer")
            arg_list.append(str(self.sec_per_turn))
            arg_list.append("--increment")
            arg_list.append(str(self.increment))
            arg_list.append("--grace")
            arg_list.append(str(self.shop_incr))
        return arg_list