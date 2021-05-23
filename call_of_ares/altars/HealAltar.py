from call_of_ares.abstract.Altar import Altar
import os


class HealAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MINOR ALTAR'
        self.text = 'Minor Altar: Heal a hero to full health'
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 2

        # Create and link the graphic
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'heal_altar.png'),
            os.path.join(self.GRAPHIC_DIR, 'heal_altar_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'heal_altar_used.png')
        )

    def _use(self):
        hero = self.master.get_hero(self.player, self.validity_fn)
        if hero is not None:
            hero.heal()
            self.consume()

    def validity_fn(self, hero):
        return hero.is_alive and hero.health < hero.BASE_HEALTH
