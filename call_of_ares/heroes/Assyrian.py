from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.Influence import Influence
from call_of_ares.hero_actions.major_powers.BowOfPower import BowOfPower
from call_of_ares.hero_actions.Attack import Attack
from call_of_ares.hero_actions.Move import Move
from call_of_ares.hero_actions.SearchArtifact import SearchArtifact
from call_of_ares.hero_actions.SearchStatue import SearchStatue
from call_of_ares.hero_actions.SearchAltar import SearchAltar


class Assyrian(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'ASSYRIAN'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 5
        self.MOVES = (2, 2, 3, 3, 4, 4)
        self.RED = 5
        self.BLUE = 3
        self.YELLOW = 2
        self.GREEN = None
        self.move = Move(self)
        self.search_artifact = SearchArtifact(self)
        self.search_statue = SearchStatue(self)
        self.search_altar = SearchAltar(self)
        self.attack = Attack(self)
        self.minor_power = Influence(self)
        self.major_power = BowOfPower(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True
