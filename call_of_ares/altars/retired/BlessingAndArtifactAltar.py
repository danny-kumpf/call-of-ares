from call_of_ares.abstract.Altar import Altar
from call_of_ares.misc.TargetingInfo import TargetingInfo
import os


class BlessingAndArtifactAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MAJOR ALTAR'
        self.text = 'Major Altar: Collect an artifact, and then gain a blessing'
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 3

        # Create and link the graphic
        self.sprite_path = os.path.join(
            'graphics', 'board_objects', 'major_altar.png')
        self.link_graphic()

    def _use(self):
        # Search an artifact
        got_artifact = False
        hero = self.master.get_hero(self.player,
                                    self.hero_validity,
                                    cancel_effect=None)
        if hero is not None:
            target_info = TargetingInfo(hero.position,
                                        [0, 1],
                                        hero.search_artifact.target_validity,
                                        linear=False,
                                        los=True,
                                        wrap=False)
            tile, artifact = self.master.get_target(target_info,
                                                    cancel_effect=None)
            if artifact is not None:
                self.player.add_artifact(artifact)
                got_artifact = True

        if got_artifact:
            # Take a blessing
            validated_input = self.ui.prompt_blessing(
                self.master.available_blessings,
                cancel_effect='FORCE'
            )
            if validated_input is None:  # turn timed out
                validated_input = 0
            blessing = self.master.available_blessings[validated_input]
            self.master.draw_blessing_from_supply(self.player, blessing)

            self.consume()

    def hero_validity(self, hero):
        return hero.is_alive and not hero.search_artifact.is_restricted
