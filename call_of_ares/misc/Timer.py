import time


class Timer:
    def __init__(self, master, sec_per_turn=None, increment=3, grace_period=10.0):
        """
        Handles the turn timer
        """
        self.master = master
        self.is_active = (sec_per_turn is not None)

        # Base turn timer
        self.SEC_PER_TURN = sec_per_turn

        # How much extra time players get from dice results and consumable use
        self.increment = increment

        # Extra time accumulated so far this turn
        self.accumulated_incr = 0

        # The system time at which this turn started
        self.current_turn_start_time = None

        # The system time at which the timer was paused; or None if timer is
        # not currently paused
        self.paused_at = None
        self.is_paused = False

        # As of the last time we resumed the timer, for how many total seconds
        # have we been paused this turn?
        self.paused_for = 0

        # Set the minimum time a player should get for the shopping phase
        self.min_shop_time = grace_period

    def reset(self):
        """
        Call this fn to start a new turn and reset the timer
        :return:
        """
        self.current_turn_start_time = time.time()
        self.accumulated_incr = 0
        self.paused_for = 0
        if self.is_paused:
            self.paused_at = time.time()

    def is_elapsed(self):
        """
        :return:
            Bool, whether or not the timer has elapsed for the turn
        """
        if self.get_remaining() is None:
            return False
        return self.get_remaining() < 0

    def add_increment(self):
        self.accumulated_incr += self.increment

    def pause(self):
        if not self.is_paused:
            self.paused_at = time.time()
            self.is_paused = True

    def resume(self):
        if self.is_paused:
            self.paused_for += (time.time() - self.paused_at)
            self.paused_at = None
            self.is_paused = False

    def get_remaining(self):
        """
        Get remaining time for this turn in seconds
        :return:
        """
        if not self.is_active or self.current_turn_start_time is None:
            return None

        current_time = self.paused_at if self.is_paused else time.time()
        return (self.SEC_PER_TURN + self.accumulated_incr + self.paused_for
                - (current_time - self.current_turn_start_time))

    def to_string(self):
        """
        Return a string representation of time remaining for the turn, mm:ss
        :return:
        """
        remaining = self.get_remaining()
        if remaining is None:
            return None
        else:
            remaining = int(remaining)# + 1
            remaining = max(remaining, 0)
            minutes = remaining//60
            seconds = remaining - 60*minutes
            return '%02d:%02d' % (minutes, seconds)

    def add_time_for_shopping(self):
        """
        Add min_shop_time to the clock
        :return:
        """
        self.accumulated_incr += self.min_shop_time

        # The code below does not add time if you already had > min_shop_time
        # left when you entered the shop. But that creates bad incentives.
        # rem = self.get_remaining()
        # if rem <= self.min_shop_time:
        #     self.accumulated_incr += (self.min_shop_time - rem)