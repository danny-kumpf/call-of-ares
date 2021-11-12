from call_of_ares.abstract.Altar import Altar
import os


class HealAltar(Altar):
    def __init__(self, master, tile):
        super().__init__(master, tile)
        self.NAME = 'MINOR ALTAR'
        self.text = 'Minor Altar: Attach GUARDIAN ANGEL to a hero'
        self.PHASE = 'PLAYER_ACTION'
        self.REQUIRED_ROLL = 2

        # Create and link the graphic
        self.link_graphic(
            os.path.join(self.GRAPHIC_DIR, 'heal_altar.png'),
            os.path.join(self.GRAPHIC_DIR, 'heal_altar_unused.png'),
            os.path.join(self.GRAPHIC_DIR, 'heal_altar_used.png')
        )

    def get_description(self):
        return ('%s\n'
                '\n'
                'Attach to one of your heroes. The next time that hero dies,'
                ' you do not take a death token, and the hero may respawn'
                ' adjacent to where they died.'
                % (self.NAME))

    def _use(self):
        hero = self.master.get_hero(self.player, self.validity_fn)
        if hero is not None:
            hero.n_heal_altars += 1
            hero.unused_heal_altars.append(self)
            self.ui.display_attach_heal_altar(hero, self)
            self.consume()
            self.graphic.switch_to_unused()  # we're on the card now, and unused

    def validity_fn(self, hero):
        return hero.is_alive
