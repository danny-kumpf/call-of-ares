import call_of_ares.hero_actions.Attack as Attack  # note: circular import
import call_of_ares.hero_actions.Move as Move
import call_of_ares.hero_actions.SearchArtifact as SearchArtifact
import call_of_ares.hero_actions.SearchStatue as SearchStatue
import call_of_ares.hero_actions.SearchAltar as SearchAltar
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.graphics.BoardObjectGraphic import BoardObjectGraphic
from call_of_ares.graphics.HeroCard import HeroCard
import os
import copy


class Hero:
    """
    Abstract class representing a Hero
    """

    def __init__(self, master, position=(0, 0)):

        # Game objects
        self.master = master
        self.ui = master.ui
        self.player = None

        # Hero constants
        self.BASE_HEALTH = None
        self.MOVES = (None,)*6
        self.RED = None
        self.BLUE = None
        #self.NAME = "UNKNOWN"

        # Hero actions
        self.move = Move.Move(self)
        self.search_artifact = SearchArtifact.SearchArtifact(self)
        self.search_statue = SearchStatue.SearchStatue(self)
        self.search_altar = SearchAltar.SearchAltar(self)
        self.attack = Attack.Attack(self)
        self.minor_power = None
        self.major_power = None

        # Hero variables
        self.health = self.BASE_HEALTH
        self.position = position
        self.is_alive = False  # start de-spawned
        self.moved_this_turn = False  # used for Assyrian only as of now
        self.n_heal_altars = 0
        self.unused_heal_altars = []
        self.respawn_position = None

        # Graphic objects
        self.graphic = None
        self.hero_card_graphic = None

    def get_description(self):
        plr_str = '' if self.player is None else " (%s)" % self.player.NAME
        return (
            "%s%s\n"
            "\n"
            "Health: %i / %i"
            %(self.NAME, plr_str, self.health, self.BASE_HEALTH)
        )

    def set_player(self, player):
        self.player = player
        self.search_statue.set_player(player)
        self.search_artifact.set_player(player)
        self.search_altar.set_player(player)
        self.move.set_player(player)
        self.attack.set_player(player)
        self.minor_power.set_player(player)
        self.major_power.set_player(player)
        self.link_graphic()  # requires player for correct colors

    def link_graphic(self):
        if self.player is not None:
            sprite_path = os.path.join(
                'graphics',
                'hero_headshots',
                '%s_%s.png' % (self.NAME.lower(), self.player.color.lower()))
            self.graphic = BoardObjectGraphic(self, sprite_path)
            self.hero_card_graphic = HeroCard(self.master.grm, self)

    def link_draft_graphic(self):
        """
        This function is only called when Hero objects are created for display
        in the hero draft
        :return:
        """
        self.graphic = HeroCard(self.master.grm, self, size=(160, 400))

    def un_restrict_all(self):
        """
        If any of this hero's actions are restricted, un-restrict them
        :return:
        """
        actions = [
            self.move,
            self.search_artifact,
            self.search_statue,
            self.search_altar,
            self.attack,
            self.minor_power,
            self.major_power
        ]
        for action in actions:
            if action.is_restricted:
                action.is_restricted = False
            if hasattr(action, 'uses_this_turn'):
                action.uses_this_turn = 0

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
        if len(self.unused_heal_altars) == 0:
            self.respawn_position = None  # it's set elsewhere, but just in case
            self.player.death_tokens += 1
            self.player.victory_points -= 2
        else:
            self.respawn_position = copy.copy(self.position)
        self.is_alive = False
        self.master.board.remove(self.position, self)
        self.ui.display_hero_death(self)

        # Make sure dead heroes can take no actions. Would only be relevant if
        # a player's hero died on his own turn, but that IS possible.
        for action in self.player.hero_actions:
            if action.hero is self:
                action.is_restricted = True

        if self.player.is_turn:
            self.player.spawn_heroes()
