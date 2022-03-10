import call_of_ares.graphics.graphics_constants as gc
from call_of_ares.graphics.generic.BoxWithImage import BoxWithImage
from call_of_ares.graphics.generic.BoxWithText import BoxWithText
from call_of_ares.graphics.gui.Button import Button
from call_of_ares.graphics.gui.LabeledCheckbox import LabeledCheckbox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class MainMenu(BoxWithImage):
    """
    Main menu screen for Call of Ares.
    - Title
    - Buttons for:
        - "New Singpleplayer game"
        - "Load Singleplayer Game"
        - "Join Multiplayer Game"
        - "Host Multiplayer Game (Coming Soon)"
    """
    def __init__(self, game_menu):
        img_path = os.path.join('graphics',
                                'backgrounds',
                                'the-knight-warrior-art.jpg')
        super().__init__(size=gc.SCREEN_SIZE_PX,
                         img_path=img_path,
                         border_w=10,
                         border_clr=gc.BLACK)
        self.game_menu = game_menu

        title_sz = (1560, 120)
        title = BoxWithText(
            size=title_sz,
            color=gc.LIGHT_GRAY,
            text="Call of Ares",
            text_clr=gc.BLACK,
            text_sz=100,
            border_w=10,
            border_clr=gc.BLACK
        )
        title_rect = pygame.Rect(
            title.BORDER_WIDTH + 10,
            title.BORDER_WIDTH + 10,
            title_sz[0],
            title_sz[1])
        self.add_child('title', title, title_rect)

        new_sp_sz = (700, 80)
        new_sp = Button(
            size=new_sp_sz,
            bg_color=gc.ORANGE,
            text="Singleplayer",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        new_sp.register_on_click_fn(self.game_menu.new_singleplayer_game)
        new_sp_rect = pygame.Rect(450, 500, new_sp_sz[0], new_sp_sz[1])
        self.add_child('new_sp', new_sp, new_sp_rect)

        join_mp_sz = (700, 80)
        join_mp = Button(
            size=new_sp_sz,
            bg_color=gc.ORANGE,
            text="Multiplayer",
            text_clr=gc.BLACK,
            border_w=8,
            border_clr=gc.BLACK
        )
        join_mp.register_on_click_fn(self.game_menu.join_multiplayer_game)
        join_mp_rect = pygame.Rect(
            new_sp_rect[0],
            new_sp_rect[1] + new_sp_rect[3] + 50,
            join_mp_sz[0],
            join_mp_sz[1])
        self.add_child('join_mp', join_mp, join_mp_rect)

        checkbox_test_sz = (250, 80)
        checkbox_test = LabeledCheckbox(
            size=checkbox_test_sz,
            label="TEST",
            border_w=8
        )
        checkbox_test.register_on_click_fn(self.print_nonsense)
        checkbox_test_rect = pygame.Rect(
            join_mp_rect[0] + join_mp_rect[2] + 50,
            join_mp_rect[1],
            checkbox_test_sz[0],
            checkbox_test_sz[1])
        self.add_child('checkbox_test', checkbox_test, checkbox_test_rect)

        self.redraw()

    def print_nonsense(self):
        print("nonsense")