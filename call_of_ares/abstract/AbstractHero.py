class AbstractHero:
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
        self.search = None
        self.attack = None
        self.minor_power = None
        self.major_power = None

        # Hero variables
        self.health = self.BASE_HEALTH
        self.position = position
        self.is_alive = None

    def take_damage(self):
        self.health -= 1
        self.ui.display_take_damage(self)
        if self.health <= 0:
            self.pass_into_the_great_beyond()

    def pass_into_the_great_beyond(self):
        self.is_alive = False
        self.master.board.update(self.position, None)
        self.player.death_tokens += 1
        self.player.victory_points -= 2
        self.ui.display_hero_death(self)
