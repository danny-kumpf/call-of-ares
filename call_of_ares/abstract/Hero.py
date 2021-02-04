class Hero:
    """
    Abstract class representing a Hero
    """

    def __init__(self, master, ui, player, position):

        # Game objects
        self.master = master
        self.ui = ui
        self.player = player

        # Hero constants
        self.BASE_HEALTH = None
        self.MOVES = (None,)*6
        self.RED = None
        self.BLUE = None
        self.YELLOW = None
        self.GREEN = None

        # Hero actions
        self.move = None
        self.search_artifact = None
        self.search_statue = None
        self.search_altar = None
        self.attack = None
        self.minor_power = None
        self.major_power = None

        # Hero variables
        self.health = self.BASE_HEALTH
        self.position = position
        self.is_alive = None
        self.moved_this_turn = False  # used for Assyrian only as of now

    def take_damage(self):
        self.health -= 1
        self.ui.display_take_damage(self)
        if self.health <= 0:
            self.pass_into_the_great_beyond()

    def heal(self, n=None):
        if n is None:
            n = self.BASE_HEALTH - self.health
        orig_hp = self.health
        self.health = min(self.BASE_HEALTH, self.health + n)
        self.ui.display_heal(self, orig_hp)

    def pass_into_the_great_beyond(self):
        self.is_alive = False
        self.master.board.remove(self.position, self)
        self.player.death_tokens += 1
        self.player.victory_points -= 2
        self.ui.display_hero_death(self)

        # Make sure dead heroes can take no actions. Would only be relevant if
        # a player's hero died on his own turn, but that IS possible.
        for action in self.player.hero_actions:
            if action.hero is self:
                action.is_restricted = True
