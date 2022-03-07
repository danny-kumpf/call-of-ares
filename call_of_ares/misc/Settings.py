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
        self.player_names = ["Player1", "Player3", "Player3"]
        self.start_time = datetime.now()
        self.seed = self.start_time.timestamp()

    def set_n_players(self, n):
        self.n_players = n
        if n == 3 and len(self.player_names) > 3:
            self.player_names.pop(len(self.player_names) - 1)
        elif n == 4 and len(self.player_names) < 4:
            self.player_names.append("Player4")
