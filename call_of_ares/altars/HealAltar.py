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
        self.sprite_path = os.path.join(
            'dist', 'graphics', 'board_objects', 'heal_altar.png')
        self.link_graphic()

    def use(self):
        hero = self.master.get_hero(self, self.validity_fn)
        if hero is not None:
            hero.heal()
            self.consume()

    def validity_fn(self, hero):
        return hero.is_alive and hero.health < hero.BASE_HEALTH
