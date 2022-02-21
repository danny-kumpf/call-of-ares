from call_of_ares.graphics.LeftPanelGroup import LeftPanelGroup
from call_of_ares.graphics.generic.BoxParagraph import BoxParagraph
from call_of_ares.graphics.BoardGraphic import BoardGraphic
from call_of_ares.graphics.HeroDraftGraphic import HeroDraftGraphic
from call_of_ares.graphics.generic.Graphical import Graphical
from call_of_ares.graphics.conversions import Coordinate
from call_of_ares.altars.HealAltar import HealAltar
from call_of_ares.graphics.HeroCard import HeroCard
import call_of_ares.graphics.graphics_constants as gc
import numpy as np
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class GraphicsMaster(Graphical):
    """
    This class handles the graphical interface with pygame
    """

    def __init__(self, master):
        self.master = master
        size = (1600, 863)
        display = pygame.display.set_mode(size)
        super().__init__(size=size)
        self.image = display

        # Some constants
        self.BOARD_RECT = pygame.Rect(771, 0, 829, 863)  # in pixels
        self.LEFT_PANEL_RECT = pygame.Rect(0, 0, 1600-829, 863)
        self.BKGD_CLR = (255, 255, 255)  # white
        self.PPH = 71.5  # pixels per hex from flat to flat
        self.HOVER_BOX_SZ = (220, 150)

        self.currently_hovered = None
        self.showing_range_for = None

        self.save_idx = 0

        self.board = BoardGraphic(self, game_obj=self.master.board)
        #self.board.parents.append(self)
        self.add_child('board', self.board, self.BOARD_RECT)
        self.left_panel = LeftPanelGroup(self.LEFT_PANEL_RECT[2:], self)
        #self.left_panel.parents.append(self)
        self.add_child('left_panel', self.left_panel, self.LEFT_PANEL_RECT)
        self.right_panel_shows_board = True

        # self.play_state = GroupOfGraphics()
        # self.play_state.add('left_panel', self.left_panel, self.LEFT_PANEL_RECT)
        # self.play_state.add('board', self.board, self.BOARD_RECT)
        #
        # self.draft_state = GroupOfGraphics()
        # self.draft_state.add('left_panel', self.left_panel, self.LEFT_PANEL_RECT)
        # self.draft_state.add('hero_draft', HeroDraftGraphic(self), self.BOARD_RECT)
        #
        # self.states = {
        #     "PLAY": self.play_state,
        #     "DRAFT": self.draft_state
        # }
        #
        # self.current_state = self.play_state
        # self.state_name = "PLAY"

        # Sounds
        self.hitmarker_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'hitmarker_sound.wav'))
        self.death_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'death_sound.mp3'))
        self.move_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'footsteps.mp3'))
        self.victory_token_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'victory_token_sound.mp3'))
        self.cancel_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'forced_redo.wav'))
        self.game_over_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'victory_fanfare.wav'))
        self.fail_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'fail.wav'))
        self.success_non_hit_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'success_non_hit.mp3'))
        self.turn_start_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds', 'turn_start.wav'))
        self.timer_tick_sound = pygame.mixer.Sound(
            os.path.join('graphics', 'sounds',
                         '268108__nenadsimic__button-tick.wav'))

        self.redraw()

    # def switch_to_state(self, state_name):
    #     """
    #     Switch into the indicated state and redraw
    #     :param state:
    #     :return:
    #     """
    #     self.current_state = self.states[state_name]
    #     self.state_name = state_name
    #     self.redraw()

    def add_hero_draft(self):
        """
        I don't know exactly how to solve this. These lines require the
        draftable_heroes list in master to be compiled, but those heroes require
        that the graphics master exist in order to be instantiated.
        [EDIT - pretty sure this was solved, since it's working. I think the
                resolution was to make heroes not require the graphics master.
                But see note in GameMaster's __init__, this is one of the
                circular dependencies I'm talking about
        ]
        :return:
        """
        self.remove_child('board')
        hero_draft = HeroDraftGraphic(self)
        self.add_child('hero_draft', hero_draft, self.BOARD_RECT)
        self.right_panel_shows_board = False
        self.redraw()

    def remove_hero_draft(self):
        self.children.remove('hero_draft')
        self.right_panel_shows_board = True
        self.add_child('board', self.board, self.BOARD_RECT)
        self.redraw()

    def redraw(self):
        """
        Same as super()'s redraw, except that we have to display.update(), and
        we don't need to worry about parents
        :return:
        """
        #for idx in range(self.current_state.n):
        for idx in range(self.children.n):
            self.draw_at(idx)
        if self.currently_hovered is not None:
            self.image.blit(self.highlight_layer, (0, 0))
        pygame.display.update()

    # def draw_at(self, idx):
    #     """
    #     Draw our child sub-graphic at this index onto our image
    #     :param idx:
    #     :return:
    #     """
    #     self.blit(self.current_state.graphics[idx].image,
    #               self.current_state.rects[idx][0:2])

    def redraw_child(self, graphic):
        """
        Same as super()'s redraw_child, except that we have to display.update()
        :return:
        """
        if self.accepting_updates:
            idx = self.children.find(graphic)
            if idx >= 0:
                self.draw_at(idx)
            pygame.display.update()

    def redraw_board(self):
        self.blit(self.board.image, self.BOARD_RECT[0:2])
        pygame.display.update()

    def add_hero_card(self, hero):
        idx = hero.player.index
        self.left_panel[idx].add_hero_card(hero.hero_card_graphic)

    def add_artifact(self, player, artifact):
        idx = player.index
        self.left_panel[idx].children['consumables'][0].add(artifact.graphic)

    def add_altar(self, player, altar):
        idx = player.index
        self.left_panel[idx].children['consumables'][0].add(altar.graphic)

    def add_blessing(self, player, blessing):
        idx = player.index
        self.left_panel[idx].children['blessings'][0].add(blessing.graphic)

    def add_token(self, player, token, new_token):
        idx = player.index
        if new_token:
            token_box = self.left_panel[idx].children['tokens'][0]
            pos = len(token_box.children['array'][0].children.graphics)
            token_box.add(token.graphic, pos, 0)
        else:
            token.graphic.set_counter()

    def add_available_blessing(self, blessing):
        for idx in range(self.master.settings.n_players):
            self.left_panel[idx].children['blessing_store'][0].add(
                blessing.graphic)

    def add_misc_action(self, action):
        idx = action.player.index
        self.left_panel[idx].children['misc'][0].add(action.graphic)

    def remove_misc_action(self, action):
        idx = action.player.index
        self.left_panel[idx].children['misc'][0].remove(action.graphic)

    def reset_misc_actions(self, player):
        idx = player.index
        misc_graphics = self.left_panel[idx].children['misc'][0]
        container = misc_graphics.children['container'][0]
        items = container.children.graphics
        to_remove = [g for g in items if g.game_obj.NAME != 'BACK']
        for g in to_remove:
            misc_graphics.remove(g)

    def remove_available_blessing(self, blessing):
        for idx in range(self.master.settings.n_players):
            self.left_panel[idx].children['blessing_store'][0].remove(
                blessing.graphic)

    def move_die(self, die, mv_from, mv_to):
        """
        Move a die from mv_from to mv_to. If mv_from is None, then we're adding
        a totally new die. If mv_to is None, then we're removing a die.
        :param die:
        :param mv_from:
        :param mv_to:
        :return:
        """
        idx = die.player.index
        if mv_from is not None:
            self.left_panel[idx].dice_containers[mv_from].remove(die.graphic)
        if mv_to is not None:
            self.left_panel[idx].dice_containers[mv_to].add(die.graphic)

    def update_stats(self, player):
        """
        Update the player stats whenever they change
        :return:
        """
        idx = player.index
        self.left_panel[idx].children['stats'][0].update_stats()

    def update_dice_store(self, player):
        idx = player.index
        self.left_panel[idx].children['store'][0].update_store()

    def update_money(self, player_idx):
        self.left_panel[player_idx].children['store'][0].update_money()

    def old_get_clicked(self, pos):
        """
        This was called "get_clicked" before those were standardized to do
        something else.
        TODO: Lots of spaghetti in here. Have to refactor. This function does
              like five different things under different conditions.
        If click on RIGHT PANEL:
          If drafting, then return a len-1 list containing the Hero obj for the
          hero card that was clicked (if click on empty space, [])
          Otherwise, return a len-1 list of the coordinate that was clicked
        If click on LEFT PANEL:
          Return the list of game objects sitting under the click
        """
        obj_list = []

        # Figure out which panel the click was on
        if self.BOARD_RECT.collidepoint(pos):
            #if self.state_name == "DRAFT":
            if not self.right_panel_shows_board:
                # We're still drafting, so the baord isn't visible
                inner_pos = (pos[0] - self.BOARD_RECT[0],
                             pos[1] - self.BOARD_RECT[1])
                graphic_list = self.children['hero_draft'][0].get_clicked(
                    inner_pos)
                hc = next((g for g in graphic_list if isinstance(g, HeroCard)),
                          None)
                obj_list = [] if hc is None else [hc.hero]

            else:
                coord = Coordinate.from_pgpix(
                    np.array([pos[0] - self.BOARD_RECT[0],
                              pos[1] - self.BOARD_RECT[1]])
                )
                obj_list = [coord.hex]

        elif self.LEFT_PANEL_RECT.collidepoint(pos):
            inner_pos = (pos[0] - self.LEFT_PANEL_RECT[0],
                         pos[1] - self.LEFT_PANEL_RECT[1])
            graphic_list = self.left_panel.active.get_clicked(inner_pos)
            obj_list = [g.game_obj for g in graphic_list
                        if g.game_obj is not None]
        return obj_list

    def on_hover(self, pos):
        graphics_list = self.get_clicked(pos)
        obj_list = [g.game_obj for g in graphics_list if g.game_obj is not None]

        found_hoverable = False
        for obj in obj_list:
            if not hasattr(obj, 'get_description'):
                continue

            # Objects with the get_description attr are "hoverable"
            found_hoverable = True

            if obj is self.currently_hovered:
                break

            # Show anything we need to for this object
            self.clear_hover()
            self.show_hover_box_for(obj, pos)
            self.highlight_range_for(obj)
            self.redraw()

            # Only display the hover for the topmost hoverable item in the stack
            break

        if not found_hoverable and self.currently_hovered is not None:
            self.clear_hover()

        return obj_list

    def show_hover_box_for(self, obj, pos):
        """
        Create a text box with the object description, and blit it onto the
        highlight layer. Does NOT redraw/update the canvas.

        :param obj:
            Game object that the player is hovering over
        :param pos:
            Position of the player's mouse
        :return:
            Sets self.currently_hovered and self.is_highlighted
        """
        text_box = BoxParagraph(
            size=self.HOVER_BOX_SZ,
            color=gc.WHITE,
            text=obj.get_description(),
            text_sz=15,
            text_clr=gc.BLACK
        )
        blit_pos = list(pos)
        if blit_pos[0] + self.HOVER_BOX_SZ[0] > self.LEFT_PANEL_RECT[2]:
            blit_pos[0] -= self.HOVER_BOX_SZ[0]
        if blit_pos[1] + self.HOVER_BOX_SZ[1] > self.LEFT_PANEL_RECT[3]:
            blit_pos[1] -= self.HOVER_BOX_SZ[1]
        self.highlight_layer.blit(text_box.image, tuple(blit_pos))
        self.currently_hovered = obj
        self.is_highlighted = True

    def highlight_range_for(self, obj):
        """
        If obj is a targetable action, highlight the reachable tiles on the
        board. Does NOT redraw/upate the canvas.
        :param obj:
            Object that we want to show range for. If this object is not
            targetable, then no-op
        :return:
            Sets self.showing_range_for if this obj is targetable
        """
        # Range highlighting
        if (hasattr(obj, 'get_target_info')
                and (not hasattr(obj, 'is_hidden') or not obj.is_hidden)
                and self.right_panel_shows_board
        ):
            ti_list = self.get_all_target_infos(obj)
            for idx, ti in enumerate(ti_list):
                self.master.ui.display_range(
                    ti, color=gc.RANGE_COLORS[idx])
                self.showing_range_for = obj

    def clear_hover(self):
        self.currently_hovered = None
        self.is_highlighted = False
        self.highlight_layer.fill((0, 0, 0, 0))
        self.redraw()
        if self.showing_range_for is not None:
            self.board.clear_range(redraw=True)
            self.showing_range_for = None

    def get_all_target_infos(self, obj):
        """
        Some objects can return more than one target info depending on the
        argument for get_target_info. This function returns a list of all
        possible target infos that the object can produce.
        TODO: This is a suspicious design choice, because it imposes a silent
              requirement that all get_target_info functions must take either no
              argument, or a single integer.
        :param obj:
        :return:
        """
        all_target_infos = []
        too_many_args = False
        index_oob = False
        i = 0
        while not too_many_args and not index_oob:
            try:
                all_target_infos.append(obj.get_target_info(i))
                i += 1
            except TypeError:
                too_many_args = True
            except IndexError:
                index_oob = True

        if len(all_target_infos) == 0:
            # Calling with arguments failed, so it's a no-arg call
            all_target_infos = [obj.get_target_info()]

        return all_target_infos

    def update_active_player(self):
        """
        Make sure that the blessing list for the active player is the only one
        accepting updates
        :return:
        """
        for idx in range(self.master.settings.n_players):
            self.left_panel[idx].children['blessing_store'][
                0].accepting_updates = (idx == self.master.player_idx)

    def add_store_icon(self, graphic):
        idx = graphic.game_obj.player.index
        self.left_panel[idx].children['store'][0].add_purchase_icon(graphic)

    def display_resolving(self, action):
        if action.graphic is not None:
            action.graphic.highlight(gc.ORANGE)

    def not_resolving(self, action):
        if action.graphic is not None:
            action.graphic.un_highlight()

    def update_info_box(self, header_str, prompt_str, info=None, override=None,
                        for_player=None):
        if override is not None:
            text = override
        else:
            text = 'Highlighted: %s\n<< %s >>' % (header_str, prompt_str)
            if info is not None:
                text = '%s\n%s' % (info, text)
            # if len(self.master.resolving) > 0:
            #     text = 'Resolving: %s\n%s' % (self.master.resolving[-1].NAME, text)
            if self.master.ui.latest_info is not None:
                text = '%s\n%s' % (self.master.ui.latest_info, text)

        idx = None
        if for_player is not None:
            idx = for_player
        elif self.master.active_player is not None:
            idx = self.master.active_player.index
        if idx is not None:
            self.left_panel[idx].children['info'][0].set_text(text)

    def move_heal_altar_to(self, heal_altar, hero):
        """
        Attach the heal altar to the hero. Move it out of the Consumables box.
        :param heal_altar:
        :param hero:
        :return:
        """
        # Move the heal altar from Consumables onto the hero card
        idx = hero.player.index
        self.left_panel[idx].children['consumables'][0].remove(heal_altar.graphic)
        hero.hero_card_graphic.add_heal_altar(heal_altar.graphic)

        # Create a new (used) graphic to remain in consumables
        # TODO: Is this dangerous because we don't have any other references
        #       to this object?
        new_altar = HealAltar(self.master, tile=None)
        new_altar.graphic.switch_to_used()
        self.left_panel[idx].children['consumables'][0].add(new_altar.graphic)

    # Sounds
    def play_hitmarker(self):
        pygame.mixer.Sound.play(self.hitmarker_sound)

    def play_death(self):
        pygame.mixer.Sound.play(self.death_sound)

    def play_move(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.move_sound)

    def play_victory_token(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.victory_token_sound)

    def play_cancel(self):
        if self.master.playback_mode == 'LIVE':
            pygame.mixer.Sound.play(self.cancel_sound)

    def play_game_over(self):
        pygame.mixer.Sound.play(self.game_over_sound)

    def play_fail(self):
        pygame.mixer.Sound.play(self.fail_sound)

    def play_success_non_hit(self):
        pygame.mixer.Sound.play(self.success_non_hit_sound)

    def play_turn_start(self):
        pygame.mixer.Sound.play(self.turn_start_sound)

    def play_timer_tick(self):
        pygame.mixer.Sound.play(self.timer_tick_sound)
