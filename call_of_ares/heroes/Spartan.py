from call_of_ares.abstract.Hero import Hero
from call_of_ares.hero_actions.minor_powers.SwiftAttack import SwiftAttack
from call_of_ares.hero_actions.major_powers.VersatileSkills import VersatileSkills


class Spartan(Hero):
    def __init__(self, player, position=(0, 0)):
        self.NAME = 'SPARTAN'  # need to call before super()
        super().__init__(player, position)
        self.BASE_HEALTH = 10
        self.MOVES = (1, 2, 2, 3, 4, 6)
        self.RED = 3
        self.BLUE = 5
        self.minor_power = SwiftAttack(self)
        self.major_power = VersatileSkills(self)
        self.health = self.BASE_HEALTH
        self.link_graphic()

        # For Versatile Skills
        self.all_minor_powers = []

    def set_player(self, player):
        super().set_player(player)
        self.player.start_turn_functions.append(self.compile_minor_powers)

    def compile_minor_powers(self):
        """
        Get a list of all minor powers available for use with Versatile Skills.
        Versatile Skills creates new instances of these for the Spartan to use.
        VS removes from this list every time we use a power, and the list is
        refreshed every turn.
        :return:
        """
        self.all_minor_powers = [hero.minor_power
                                 for player in self.master.player_list
                                 for hero in player.heroes]
