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
        self.sec_per_turn = 90.0
        self.increment = 3.0
        self.shop_incr = 10.0
        self.p1_name = "Player1"
        self.p2_name = "Player2"
        self.p3_name = "Player3"
        self.p4_name = "Player4"
        self.start_time = datetime.now()
        self.seed = self.start_time.timestamp()
