from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.Atlatl import Atlatl
from call_of_ares.hero_actions.major_powers.SpurOn import SpurOn
from call_of_ares.hero_actions.Attack import Attack
from call_of_ares.hero_actions.Move import Move
from call_of_ares.hero_actions.SearchArtifact import SearchArtifact
from call_of_ares.hero_actions.SearchStatue import SearchStatue
from call_of_ares.hero_actions.SearchAltar import SearchAltar


class Aztec(Hero):
    def __init__(self, master, ui, player, position):
        self.NAME = 'AZTEC'  # need to call before super()
        super().__init__(master, ui, player, position)
        self.BASE_HEALTH = 5
        self.MOVES = (1, 2, 3, 4, 5, 6)
        self.RED = 1
        self.BLUE = 1
        self.YELLOW = 1
        self.GREEN = None
        self.move = Move(self)
        self.search_artifact = SearchArtifact(self)
        self.search_statue = SearchStatue(self)
        self.search_altar = SearchAltar(self)
        self.attack = Attack(self)
        self.minor_power = Atlatl(self)
        self.major_power = SpurOn(self)
        self.health = self.BASE_HEALTH
        self.is_alive = True



