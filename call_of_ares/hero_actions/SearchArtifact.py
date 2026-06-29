from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.abstract.Artifact import Artifact
import call_of_ares.abstract.Hero as Hero
from call_of_ares.misc.TargetingInfo import TargetingInfo


class SearchArtifact(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.master)
        self.NAME = 'SEARCH ARTIFACT'
        self.hero = hero
        self.text = '%s: SEARCH ARTIFACT' % self.hero.NAME
        self.roll_type = 'SEARCH_ARTIFACT'

    def get_description(self):
        return ('(%s) %s\n'
                ' Roll:  %i\n'
                'Range:  0-1 (NLR, LoS)\n'
                '\n'
                'COLLECT an artifact within range that does not share its tile'
                ' with an enemy hero.'
                % (self.hero.NAME, self.NAME, self.hero.BLUE))

    def get_target_info(self):
        return TargetingInfo(self.hero.position,
                             [0, 1],
                             self.target_validity,
                             linear=False,
                             los=True,
                             wrap=False)

    def _use(self, die, cancel_effect=None, required_roll=None, roll_type=None):
        target_info = self.get_target_info()
        self.ui.display_range(target_info, targeting=True)
        tile, artifact = self.master.get_target(target_info,
                                                cancel_effect=cancel_effect)

        if artifact is None:
            # User cancelled this search
            result = -1
        else:
            if required_roll is None:
                required_roll = self.hero.BLUE
            if roll_type is None:
                roll_type = self.roll_type

            roll, result = die.perform_roll(roll_type,
                                            required_roll,
                                            is_hit=False)
            if result == 1:
                self.player.add_artifact(artifact)
        return int(result)

    def target_validity(self, entities):
        """
        This function gets called on each board tile's contents to determine
        whether that tile is a valid target for this action.
        :param entities:
            board.entities[tile] for some tile
        :return:
            bool (tile has valid target)
            Artifact (an artifact, if such a thing exists, or None)
        """
        artifact = None
        valid = False

        for item in entities:
            if isinstance(item, Artifact):
                artifact = item
                valid = True
            elif isinstance(item, Hero.Hero) and item not in self.player.heroes:
                return False, None

        return valid, artifact
