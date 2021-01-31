from call_of_ares.abstract.DiceAction import DiceAction
from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.misc.TargetingInfo import TargetingInfo


class Search(DiceAction):
    def __init__(self, hero):
        super().__init__(hero.player)
        self.hero = hero
        self.text = '%s: SEARCH' % self.hero.NAME

    def use(self, die):
        # TODO: implement for crowns
        targets = self.master.board.get_valid_targets(
            TargetingInfo(self.hero.position,
                          [0, 1],
                          self.target_validity,
                          linear=False,
                          los=True,
                          wrap=False)
        )
        tile, artifact = self.ui.prompt_target(targets)
        if artifact is None:
            # TODO
            self.ui.display_no_targets('SEARCH')
            result = -1
        else:
            roll, result = die.perform_roll('SEARCH', self.hero.BLUE)
            if result == 1:
                self.player.add_artifact(artifact)
                self.master.board.remove(tile, artifact)

        return int(result)

    def get_valid_dice(self):
        return {'BLUE', 'PINK'}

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
        artifact = next((item for item in entities
                        if isinstance(item, Artifact)), None)
        valid = artifact is not None
        return valid, artifact
