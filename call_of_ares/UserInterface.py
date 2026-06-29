import call_of_ares.misc.slugify as slugify
from call_of_ares.misc.PopUpAction import PopUpAction
from call_of_ares.misc.BackAction import BackAction
from call_of_ares.abstract.Action import Action
from call_of_ares.abstract.Token import Token
from call_of_ares.abstract.Artifact import Artifact
from call_of_ares.abstract.Altar import Altar
from call_of_ares.abstract.Blessing import Blessing
from call_of_ares.abstract.Die import Die
from call_of_ares.misc.TargetingInfo import TargetingInfo
from call_of_ares.server_client.Message import Message
import random
import copy
import time
import sys
try:
    import termios
    SYS = 'LINUX'
except ImportError:
    try:
        import msvcrt
        SYS = 'WINDOWS'
    except ImportError:
        SYS = 'UNKNOWN'
#import pygame
import threading


class UserInterface:
    def __init__(self, master):
        self.master = master
        self.START_MESSAGE = (
            '\nWelcome to Call of Ares!\n\n'
            'All user inputs to the game are text-based. Whenever you see a \n'
            '>> symbol, the game is requesting an input. The first few \n'
            'inputs define the four players\' names. On any other prompt after\n'
            'that, you can input h to see a help message, or i to see \n'
            'informational actions you have available.\n\n'
            'Good luck!'
        )
        self.HELP_MESSAGE = (
            '\nCall Of Ares text-based interface:\n'
            '- Make selections by typing a number and hitting enter.\n'
            '- Any user input that is not one of the numbers on the shown \n'
            '  list cancels the action.\n'
            '- If cancelling this action would have a permanent effect, you\n'
            '  will be given a chance to confirm whether you want to cancel\n'
            '- In any prompt, you may enter h or help to view this message\n'
            '- In any prompt, you may enter i or info to view informational\n'
            '  options that are available to you\n'
            '\nOther useful info:\n'
            '- Games auto-save after every player action (eg, using a die or\n'
            '  artifact)\n'
            '- Saved games are stored as text files in the game_logs directory\n'
            '- You can load a saved game by passing its file name as a \n'
            '  command-line argument when you run the executable. Use just \n'
            '  the file name (with or without extension); not the full path.'
        )
        self.INFO_OPTIONS = (
            ['Show my dice', self.display_player_dice],
            ['Show my consumables (artifacts, blessings, tokens, altars)',
             self.display_all_consumables],
            ['Show my artifacts', self.display_all_artifacts],
            ['Show my blessings', self.display_all_blessings],
            ['Show my tokens', self.display_all_tokens],
            ['Show my altars', self.display_all_altars],
            ['Show my money available', self.display_money],
            ['Show my actions available on failed rolls',
             self.display_failed_roll_opotions],
            ['Show my hero base stats', self.display_hero_info],
            ['Show all heroes\' remaining health', self.display_hero_hp],
            ['Show available blessings', self.display_available_blessings],
            ['Show all players\' dice', self.display_all_players_dice],
            ['Show game-end-relevant stats', self.display_game_end_stats],
        )
        self.active_prompt_list = []
        self.latest_info = None
        self.SPECIAL_INPUTS = {'!MINOR', '!PAUSE', '!RESUME', '!RESET', '!TIMEOUT'}

    def flush_input(self):
        """
        To prevent accidental pre-moves, we want to flush the input. Sadly
        there's no built-in way to do this, but this is what stackoverflow said
        :return:
        """
        if SYS == 'LINUX':
            termios.tcflush(sys.stdin, termios.TCIOFLUSH)
        elif SYS == 'WINDOWS':
            while msvcrt.kbhit():
                msvcrt.getch()
        else:
            # mac?
            pass

    def get_raw_input(self, prompt_str=None, input_for=None):
        """
        In live mode, get an input from the user. In playback mode, retrieve the
        next input from the stored list. In multiplayer, get the next input
        from the server or the user, depending on whose turn it is.
        :return:
        """
        if self.master.playback_mode == 'LIVE':
            # Update the info box for non-acting players
            if self.master.active_player is not None:
                self.update_non_acting_info_boxes()

            if self.master.mode == "SINGLEPLAYER" or self.master.is_our_turn:
                self.flush_input()
                raw_input = self.input_with_timeout(
                    prompt_str, input_for).replace(',', '')
            else:
                # Multiplayer AND not our turn
                raw_input = self.wait_for_other_client_input()

            # We always want to append the raw_input to the game log in LIVE
            self.master.game_log.append_input(raw_input)

            if self.master.mode == "MULTIPLAYER" and self.master.is_our_turn:
                self.master.comms_master.send_game_input(raw_input)

        else:
            # We're in PLAYBACK mode
            self.advance_input_idx_to_next_game_input()
            if self.master.input_idx < len(self.master.game_log.flat_inputs):
                raw_input = self.master.game_log.at(self.master.input_idx)
                print(prompt_str, raw_input)
                self.master.input_idx += 1
            else:
                # We've hit the end of the logged inputs.
                self.master.timer.reset()  # clear any added increments
                self.master.playback_mode = 'LIVE'
                raw_input = self.get_raw_input(prompt_str, input_for)
        return raw_input

    def advance_input_idx_to_next_game_input(self):
        """
        The game_log contains both GAME_INPUTS and game-affecting server
        messages (only one of these that exists right now is MINORS_CHECKBOX).
        Advance the input index until we hit the next GAME_INPUT, and handle
        and server messages that we pass over on the way.
        :return:
        """
        while (
            len(self.master.game_log.flat_inputs) > self.master.input_idx
            and "MINORS_CHECKBOX" in self.master.game_log.at(self.master.input_idx)
        ):
            self.master.playback_switch_only_minors(Message.from_string(
                self.master.game_log.at(self.master.input_idx)))
            self.master.input_idx += 1

    def update_non_acting_info_boxes(self):
        """
        For non-acting players, give the info box a "waiting" message
        """
        info_str = ('[Waiting for %s\'s input...]'
                    % self.master.active_player.NAME)
        for player_idx in range(self.master.settings.n_players):
            if player_idx != self.master.active_player.index:
                self.master.grm.update_info_box(None, None,
                                                override=info_str,
                                                for_player=player_idx)

    def input_with_timeout(self, prompt_str, input_for=None):
        """
        Retrieve a single string from the user, on a timeout. Can probably
        replace this with pygame down the road.
        Only works on WINDOWS
        :param prompt_str:
        :return:
        """
        if input_for is None:
            input_for = lambda idx, item: idx

        sys.stdout.write('%s' % (prompt_str))
        sys.stdout.flush()
        keyboard_input = ''
        while True:
            # If the user has clicked anything, see if that is a valid input
            # (we also do hoverable descriptions in here)
            clicked_input = self.get_input_from_mouse_clicks(input_for)
            if len(clicked_input) > 0:
                user_input = clicked_input
                break

            # If the user is typing into the terminal, store their inputs so far
            if msvcrt.kbhit():
                keyboard_input, hit_enter = \
                    self.append_and_print_char_from_keyboard(keyboard_input)
                if hit_enter:
                    user_input = keyboard_input
                    break

            if self.master.timer.is_elapsed():
                print("\n\n** TURN TIMEOUT **")
                user_input = '!TIMEOUT'
                break

        return user_input

    def get_input_from_mouse_clicks(self, input_for):
        for event in self.master.generate_event():
            # Note: event.type == pygame.MOUSEBUTTONDOWN here. These are the
            #       only types of events that main.py posts to the fastevents

            obj_list = self.master.grm.old_get_clicked(event.pos)

            selectable = []
            for o in obj_list:
                if o in self.active_prompt_list:
                    selectable.append(o)
                    idx = self.active_prompt_list.index(o)
                elif isinstance(o, tuple):
                    # It's a board coorddinate
                    valid_pos = [a.position if hasattr(a, 'position') else None
                                 for a in self.active_prompt_list]
                    if o in valid_pos:
                        selectable.append(o)
                        idx = valid_pos.index(o)

            # Not sure if len could ever be > 1, but 1 as opposed to 0 means
            # that there WAS a click on something selectable
            if len(selectable) == 1:
                if isinstance(selectable[0], BackAction):
                    input_for_item = '!BACK'
                else:
                    input_for_item = input_for(idx, selectable[0])
                return '%s' % input_for_item

        return ''

    def append_and_print_char_from_keyboard(self, input_so_far):
        hit_enter = False
        byte_arr = msvcrt.getch()  # no echo (getche); print manually
        if ord(byte_arr) == 8:  # backspace key
            if len(input_so_far) > 0:
                print('\b \b', end='', flush=True)
                input_so_far = input_so_far[:-1]
        elif ord(byte_arr) == 13:  # enter_key
            print('')  # needed to move to next line
            hit_enter = True
        elif ord(byte_arr) >= 32:  # space_char
            new_chars = "".join(map(chr, byte_arr))
            input_so_far += new_chars
            print(new_chars, end='', flush=True)
        return input_so_far, hit_enter

    def wait_for_other_client_input(self):
        """
        This probably doesnt have to be its own function, now that hovers and
        on-clicks don't have to be handled in a separate thread here.
        :return:
        """
        player_str = (
            'other player' if self.master.active_player is None
            else self.master.active_player.NAME
        )
        print('[Waiting for %s\'s input...]' % player_str)
        raw_input = self.master.comms_master.get_next_other_player_input()
        return raw_input

    def begin_prompt(self, prompt_list, header_str=None, prompt_str=None,
                     cancel_effect=None, info=None, discard=False):
        """
        The things in prompt_list are the items we can select for this prompt.
        If an object is clicked after we call begin_prompt and before we call
        end_prompt, its index in this list is returned as the user input.
        The items in the list can be a number of types:
        - Game objects with a .graphic member. The graphic will be highlighted.
        - Tuples representing hex tiles. The tile will be highlighted
        - Anything else: Nothing will be displayed graphically (YET, TODO). Use
          these as placeholders in the list to make the indexes work out
        :return:
        """
        if header_str is not None and prompt_str is not None:
            self.master.grm.update_info_box(header_str, prompt_str, info)

        self.active_prompt_list = list(copy.copy(prompt_list))
        for item in self.active_prompt_list:
            if isinstance(item, PopUpAction):
                self.master.grm.add_misc_action(item)

        player = self.master.active_player
        if player is not None:
            # Append the back action, allowing it to be clicked. If it's
            # clicked, the user input index will be outside the bounds of the
            # prompt_list, and so it will cancel/go back
            if not cancel_effect == 'FORCE':
                player.back_action.graphic.set_text(
                    player.back_action.get_text(cancel_effect))
                self.active_prompt_list.append(player.back_action)

        for item in self.active_prompt_list:
            if hasattr(item, 'graphic') and not item.graphic is None:
                discard = discard and isinstance(item, Die)
                item.graphic.highlight(discard=discard)

        self.master.clear_events()

    def end_prompt(self):
        for item in self.active_prompt_list:
            if hasattr(item, 'graphic') and item.graphic is not None:
                item.graphic.un_highlight()
        self.active_prompt_list = []
        player = self.master.active_player
        if player is not None:
            self.master.grm.reset_misc_actions(player)
        self.latest_info = None
        self.master.clear_events()  # maybe only need to clear on begin_prompt

    def prompt_from_list(self, items, header_str, prompt_str, to_string=None,
                         input_for=None, cancel_effect=None, discard=False):
        """
        Prompt from a generic list of objects. The prompt prints like this:

        header_str:
            input_for(0, items[0]): to_string(items[0])
            input_for(1, items[1]): to_string(items[1])
            ...
        prompt_str >>

        Default to_string is just item.text, which is valid for most objects in
        this project. Default input_for is just the index number of that item in
        the list.
        """
        if len(items) == 0:
            print('%s: No valid targets' % prompt_str)
            return None

        if to_string is None:
            to_string = lambda item: (item.NAME
                                      if (hasattr(item, 'is_hidden')
                                          and item.is_hidden)
                                      else item.text)
            # to_string = lambda item: item.text

        if input_for is None:
            input_for = lambda idx, item: idx

        valid_inputs = []
        print('\n%s' % header_str)
        for idx, item in enumerate(items):
            input_for_item = input_for(idx, item)
            valid_inputs.append(input_for_item)
            print('    %s: %s' % (input_for_item, to_string(item)))

        self.begin_prompt(items, header_str, prompt_str, cancel_effect,
                          discard=discard)
        raw_input = self.get_raw_input('%s >> ' % prompt_str, input_for)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            valid_inputs,
            cancel_effect,
            self.prompt_from_list,
            *[items, header_str, prompt_str, to_string, input_for, cancel_effect]
        )
        return validated_input

    def prompt_action(self, valid_actions, cancel_effect=None):
        """
        [OBSOLETE, except prompt_from_list doesnt hide indexes]
        :param valid_actions: List of Actions from which to select
        :return:
            None if user cancels, else an integer index into the action list
        """

        header_str = 'Your available Actions'
        prompt_str = 'Select an Action'
        print('\n%s' % header_str)
        n_hidden = 0
        for idx, a in enumerate(valid_actions):
            idx_str = '%i: ' % (idx - n_hidden)
            if not a.is_hidden:
                print('    %s%s' % (idx_str, a.text))
            else:
                n_hidden += 1

        self.begin_prompt(valid_actions, header_str, prompt_str, cancel_effect)
        raw_input = self.get_raw_input('%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            range(len(valid_actions)),
            cancel_effect,
            self.prompt_action,
            *[valid_actions, cancel_effect],  # *args for re-calling this fn
        )

        return validated_input

    def prompt_target(self, targets, cancel_effect=None):
        """
        Give the user a list of possible target squares for this action
        :param targets:
        :return: (2-tuple of object or None)
            First element is the selected target's position. Second is the target
            object itself
        """
        if len(self.master.resolving) > 0 and self.latest_info is None:
            self.latest_info = 'Targeting: %s' % self.master.resolving[-1].NAME

        # TODO: Make this prompt_from_list once we figure out board highlihting
        # Display the targets graphically
        self.master.grm.board.display_targets(targets)
        header_str = 'Available Targets'
        prompt_str = 'Select a Target'
        print('\n%s:' % header_str)
        for idx, target in enumerate(targets):
            name = 'None' if target[1] is None else target[1].NAME
            hp = (' (%i hp)' % target[1].health if hasattr(target[1], 'health')
                  else '')
            print('    %i: Entity: %s%s | Position: %s'
                  % (idx, name, hp, target[0]))

        self.begin_prompt([t[0] for t in targets], header_str, prompt_str,
                          cancel_effect)
        raw_input = self.get_raw_input('%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            range(len(targets)),
            cancel_effect,
            self.prompt_target,
            *[targets, cancel_effect]  # *args for re-calling this function
        )

        # clear the graphical targets, highlight the selected target red
        self.master.grm.board.clear_targets(redraw=True, and_numbers=True)
        # if validated_input is not None:
        #     self.master.grm.board.highlight_at(
        #         'targets',
        #         targets[validated_input][0],
        #         color=(255, 0, 0),
        #         redraw=True
        #     )

        return validated_input

    def prompt_hero(self, heroes, cancel_effect=None):  # probably default later
        """
        Ask the player what hero they want to use
        :return:
        """
        # TODO: Make this prompt_from_list once we figure out board highlihting

        targets = [[hero.position, hero] for hero in heroes]
        self.master.grm.board.display_targets(targets)

        header_str = 'Your Heroes'
        prompt_str = 'Select a hero'
        print('\n%s:' % header_str)
        for idx, target in enumerate(heroes):
            print('    %i: %s' % (idx, heroes[idx].NAME))

        self.begin_prompt([h.position for h in heroes], header_str, prompt_str,
                          cancel_effect)
        raw_input = self.get_raw_input('%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            range(len(heroes)),
            cancel_effect,
            self.prompt_hero,
            *[heroes, cancel_effect]  # *args for re-calling this function
        )

        self.master.grm.board.clear_targets(redraw=True, and_numbers=True)
        return validated_input

    def prompt_reward(self, blessings, cancel_effect=None):
        """
        Ask the player if they want a blessing or a Minor Reward
        :return:
        """
        header_str = 'Your available Rewards'
        prompt_str = 'Select a Reward'
        print('\n%s:' % header_str)
        print('    0: Minor Reward')
        for bdx, blessing in enumerate(blessings):
            print('    %i: %s' % (bdx+1, blessing.text))

        player = self.master.active_player
        self.begin_prompt([player.take_minor_action] + blessings, header_str,
                          prompt_str, cancel_effect)
        raw_input = self.get_raw_input('%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            range(len(blessings)+1),
            cancel_effect,
            self.prompt_reward,
            *[blessings, cancel_effect]  # *args for re-calling this function
        )

        return validated_input

    def prompt_set_die(self, die, cancel_effect=None):
        header_str = 'Settable values'
        prompt_str = 'Set %s die to any value' % die.NAME

        prompt_list = ['0'] + die.player.set_die_actions  # for indexes to work
        self.begin_prompt(prompt_list, header_str, prompt_str, cancel_effect)
        raw_input = self.get_raw_input('\n%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            [1, 2, 3, 4, 5, 6],
            cancel_effect,
            self.prompt_set_die,
            *[die, cancel_effect]
        )
        return validated_input

    def prompt_dice_modification(self, die, required, success, fail_actions,
                                 allow_fail=False, is_hit=True,
                                 cancel_effect=None):
        header_str = 'Your Roll Modification Actions'
        prompt_str = 'Choose to modify or Accept'
        if success is None:
            success_str = ''
        else:
            success_str = ' (=SUCCESS)' if success else ' (=FAIL)'
        roll_str = self.display_roll(die, required, success, is_hit).strip('\n')
        prompt_list = []
        if allow_fail:
            print('    0: Fail die')
            valid_choices = range(len(fail_actions) + 2)
            prompt_list.append(die.player.fail_action)
        else:
            prompt_list.append(['0'])
            valid_choices = range(1, len(fail_actions) + 2)
        print('    1: Accept die%s' % success_str)
        prompt_list.append(die.player.accept_action)
        for idx in range(len(fail_actions)):
            print('    %i: %s' % (idx+2, fail_actions[idx].text))
        prompt_list = prompt_list + fail_actions

        if len(fail_actions) == 0 and not allow_fail:
            raw_input = '1'  # auto-accept
        else:
            self.begin_prompt(prompt_list, header_str, prompt_str, info=roll_str,
                              cancel_effect=cancel_effect)
            raw_input = self.get_raw_input('Accept or Fail roll >> ')
            self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            valid_choices,
            cancel_effect,
            self.prompt_dice_modification,
            *[die, required, success, fail_actions, allow_fail, cancel_effect]
        )
        return validated_input

    def prompt_consequential_cancel(self, effect):
        self.master.grm.play_cancel()
        info_str = 'Cancelling this action will cause it to %s.' % effect
        header_str = 'Your choices'
        prompt_str = 'Confirm Cancel?'
        print('Invalid selection. Action will be cancelled.')
        print('Cancelling this action will cause it to %s.'
              ' Do you want to cancel?' % effect)
        print('    0: No, bring me back to the previous selection\n'
              '      (any other selection defaults to "No")')
        print('    1: Yes, cancel it')

        confirm = self.master.active_player.confirm_action
        self.begin_prompt([['0'], confirm], header_str, prompt_str,
                          info=info_str, cancel_effect=None)
        raw_input = self.get_raw_input('%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            [0, 1],
            None,
            self.prompt_consequential_cancel,
            *[effect]
        )
        return validated_input

    def prompt_confirm_permanent_effect(self, action):
        self.master.grm.play_cancel()
        info_str = ''
        header_str = 'Your choices'
        prompt_str = 'Confirm %s?' % action.text
        print('\n%s' % info_str)
        print('    0: No, bring me back to the previous selection\n'
              '      (any other selection defaults to "No")')
        print('    1: Yes, do it')

        confirm = self.master.active_player.confirm_action
        self.begin_prompt([['0'], confirm], header_str, prompt_str,
                          info=info_str, cancel_effect=None)
        raw_input = self.get_raw_input('%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            [0, 1],
            None,
            self.prompt_confirm_permanent_effect,
            *[action]
        )
        return validated_input

    def prompt_aoe(self, targets_per_origin, ability_origins, cancel_effect=None):

        targets = [[origin, None] for origin in ability_origins]
        self.master.grm.board.display_targets(targets)

        print('\nAvailable targets depending on location of ability use:')
        for idx, target_list in enumerate(targets_per_origin):
            target_strs = ['Entity: %s | Position: %s'
                           % (target[1].NAME, target[0])
                           for target in target_list]
            if len(target_strs) > 0:
                print_strs = ['    %2d: %s' % (idx, target_strs[0])]
                for idx in range(1, len(target_strs)):
                    print_strs.append('        %s' % target_strs[idx])
                this_dir_str = '\n'.join(print_strs)
            else:
                this_dir_str = '    %2d: (No targets)' % idx

            print(this_dir_str)

        header_str = 'AOE attack targets'
        prompt_str = 'Select a tile'
        self.begin_prompt([t[0] for t in targets], header_str, prompt_str,
                          cancel_effect)
        raw_input = self.get_raw_input('Select a group of targets >> ')
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            range(len(targets_per_origin)),
            cancel_effect,
            self.prompt_aoe,
            *[targets_per_origin, cancel_effect]
        )

        self.master.grm.board.clear_targets(redraw=True, and_numbers=True)
        return validated_input

    def prompt_hero_start(self, targets, hero, cancel_effect=None):
        print('\nPlayer %s: Place the hero %s into one of your start tiles:'
              % (hero.player.NAME, hero.NAME))
        validated_input = self.prompt_target(targets, cancel_effect)
        return validated_input

    def prompt_player_name(self, n):
        raw_input = self.get_raw_input('\nName of Player %i >> ' % n)
        return slugify.slugify(raw_input)

    def handle_info_request(self):
        validated_input = self.prompt_from_list(
            self.INFO_OPTIONS,
            'Available INFO options:',
            'Select an info option',
            cancel_effect=None,
            to_string=lambda x: x[0]
        )
        if validated_input is not None:
            self.INFO_OPTIONS[validated_input][1]()

    def prompt_fail_adept_attack(self, choices, cancel_effect=None):
        header_str = 'Choices for ADEPT ATTACK cancel'
        prompt_str = 'Select a choice'
        print('\n%s:' % header_str)
        print('    0: Fail the die')
        print('    1: Put the die back in Ready Pool (any other action'
              ' defaults to 1)')

        self.begin_prompt(choices, header_str, prompt_str, cancel_effect)
        raw_input = self.get_raw_input('%s >> ' % prompt_str)
        self.end_prompt()

        validated_input = self.validate_response(
            raw_input,
            [0, 1],
            cancel_effect,
            self.prompt_fail_adept_attack,
            *[cancel_effect]
        )
        return validated_input

    def validate_response(self, user_input, valid_inputs, cancel_effect=None,
                          calling_fn=None, *args):
        """
        Take the raw user input and return the final input to be used by the
        prompt function that called this.
        :param valid_inputs:
        :param user_input:
        :param cancel_effect:
        :return:
            None if the action is cancelled or it times out
            Otherwise, its an integer index into the valid_inputs list
            NOTE: returning None here will cause the player to END TURN if
                  cancel_effect=='FORCE'. This is how timeouts are handled.
        """
        if user_input in self.SPECIAL_INPUTS:
            self.handle_special_input(user_input)
        if user_input == '!TIMEOUT':
            return None

        try:
            # For valid selections, return the user selection.
            if user_input in valid_inputs:  # for string inputs
                validated_input = valid_inputs.index(user_input)
            else:  # for int inputs
                assert(int(user_input) in valid_inputs)
                validated_input = int(user_input)

        except (ValueError, AssertionError):
            if self.is_info_request(user_input):
                self.handle_info_request()
                return calling_fn(*args)
            elif self.is_help_request(user_input):
                print(self.HELP_MESSAGE)
                return calling_fn(*args)

            if cancel_effect is not None and cancel_effect != 'CONT':
                if cancel_effect == 'FORCE':
                    selected = 0  # 0 means "dont cancel"
                    self.display_forced_redo(valid_inputs)
                else:
                    selected = self.prompt_consequential_cancel(cancel_effect)

                if selected == 1:
                    # Cancel. Invalid selection, cancelling has an effect, but
                    # the user is OK with that
                    self.display_cancel()
                    validated_input = None
                else:
                    # Re-Do. Invalid selection, cancelling has an effect, and
                    # user wants to re-do it
                    validated_input = calling_fn(*args)
            else:
                # Invalid selection, but no effect of cancelling
                validated_input = None
        return validated_input

    def handle_special_input(self, user_input):
        if user_input == '!MINOR':
            player = self.master.active_player
            if player is not None:
                player.only_minors = not player.only_minors
        elif user_input == '!PAUSE':
            self.master.timer.pause()
        elif user_input == '!RESUME':
            self.master.timer.resume()
        elif user_input == '!RESET':
            self.master.timer.reset()
        # Note: !TIMEOUT handled separately

    def is_info_request(self, user_input):
        return user_input.lower() in {'info', 'i'}

    def is_help_request(self, user_input):
        return user_input.lower() in {'help', 'h'}

    # DISPLAY functions below here

    def display_cancel(self):
        print('Canceled action: Invalid selection.')

    def display_forced_redo(self, options):
        #self.master.grm.play_cancel()
        print('Invalid selection. Select from: %s' % list(options))

    def display_add_die(self, player, die, loc):
        print('\n%s received a %s die, and placed it in %s!'
              % (player.NAME, die.NAME, loc))
        self.master.grm.move_die(die, None, loc)

    def display_add_victory_token(self, player):
        self.master.grm.play_victory_token()
        print('\n%s received a Victory Token! Number of tokens: %i/%i'
              % (player.NAME, player.victory_tokens, self.master.VICTORY_TOKENS_TO_END))
        self.master.grm.update_stats(player)

    def display_remove_die(self, player, die, loc):
        print('\n%s lost a %s die from %s' % (player.NAME, die.NAME, loc))
        self.master.grm.move_die(die, loc, None)

    def display_turn_start(self, player):
        print('\n--- CURRENT PLAYER: %s (%s) ---' % (player.NAME, player.color))
        self.master.grm.update_active_player()
        if self.master.is_our_turn:
            self.master.grm.play_turn_start()

    def display_all_blessings_usable(self, player):
        for b in player.blessings:
            b.graphic.switch_to_unused()

    def display_round_start(self):
        print('\n--- CURRENT ROUND: %i ---' % self.master.round)
        for p in self.master.player_list:
            self.master.grm.update_stats(p)

    def display_move(self, hero, origin, destination):
        self.master.grm.play_move()
        print('\nMoved %s from %s to %s' % (hero.NAME, origin, destination))
        self.master.grm.board.redraw_entities()
        self.master.grm.update_money(hero.player.index)

    def display_roll(self, die, required, success, is_hit=True):
        modifier_str = ''
        if die.modifier > 0:
            modifier_str = ' (+%i)' % die.modifier
        elif die.modifier < 0:
            modifier_str = ' (%i)' % die.modifier

        if required is not None:
            success_str = 'SUCCESS' if success else 'FAIL'
            result_str = ' (Required: %i; %s)' % (required, success_str)
            if not success:
                self.master.grm.play_fail()
            elif not is_hit:
                self.master.grm.play_success_non_hit()
        else:
            # Non-thresholded roll
            result_str = ''
            if die.value + die.modifier >= 6:
                self.master.grm.play_success_non_hit()
        roll_str = ('\n%s roll: %s%s%s'
                    % (die.roll_type, die.value, modifier_str, result_str))
        print(roll_str)
        return roll_str

        #die.graphic.set_text('%i' % die.value)

    def display_die_value(self, die):
        mod_sign = '+' if die.modifier > 0 else ''
        mod_str = '' if die.modifier == 0 else '%s%i' % (mod_sign, die.modifier)
        val_str = '' if die.value is None else '%i%s' % (die.value, mod_str)
        die.graphic.set_text('%s' % val_str)

    def display_take_damage(self, hero):
        self.master.grm.play_hitmarker()
        print('\nHero %s was hit! Health remaining: %i -> %i'
              % (hero.NAME, hero.health+1, hero.health))
        hero.hero_card_graphic.children['life'][0].set_text(
            '%i/%i' % (hero.health, hero.BASE_HEALTH))

    def display_add_hit(self, player):
        self.master.grm.update_stats(player)

    def display_heal(self, hero, orig_hp):
        print('\nHero %s was healed! Health remaining: %i -> %i'
              % (hero.NAME, orig_hp, hero.health))
        hero.hero_card_graphic.children['life'][0].set_text(
            '%i/%i' % (hero.health, hero.BASE_HEALTH))

    def display_hero_death(self, hero):
        self.master.grm.play_death()
        print('\nHero was killed: %s' % hero.NAME)
        self.master.grm.board.redraw_entities()  # remove dead hero
        self.master.grm.update_stats(hero.player)
        self.master.grm.update_money(hero.player.index)

    def display_add_artifact(self, player, artifact):
        disp_str = artifact.NAME if artifact.is_hidden else artifact.text
        print('\n%s picked up: %s' % (player.NAME, disp_str))
        self.master.grm.add_artifact(player, artifact)
        self.master.grm.board.redraw_entities()  # remove artifact from board
        if not artifact.is_hidden:
            artifact.graphic.switch_to_unused()

    def display_no_targets(self, obj=None):
        if obj is not None:
            self.latest_info = 'No valid targets for %s' % obj.NAME
        elif len(self.master.resolving) > 0:
            self.latest_info = ('No valid targets for %s'
                                % self.master.resolving[-1].NAME)
        else:
            self.latest_info = 'No valid targets for this action'
        print('\n%s' % self.latest_info)

    def display_dice_draw(self, player, dice_list):
        print('\n%s drew the following dice:' % player.NAME)
        for die in dice_list:
            print('    %s' % die.NAME)

    def display_gain_tokens(self, player, n, token, new_token):
        print('\n%s received %i %s!' % (player.NAME, n, token.NAME))
        self.master.grm.add_token(player, token, new_token)

    def display_available_blessings(self):
        print('\nAvailable Blessings:')
        for blessing in self.master.available_blessings:
            print('%s' % blessing.text)

    def display_add_blessing(self, player, blessing):
        print('\n%s received %s' % (player.NAME, blessing.text))
        self.master.grm.add_blessing(player, blessing)
        self.master.grm.update_money(player.index)

    def display_add_reward(self, player, reward):
        points_str = '' if reward.is_hidden else ' Points: %i' % reward.points
        print('\n%s received a %s Reward!%s'
              % (player.NAME, reward.type, points_str))
        self.master.grm.update_stats(player)

    def display_add_crown(self, player, crown):
        print('\n%s received a Crown! Points: %i' % (player.NAME, crown.points))
        #self.master.grm.add_crown(player, crown)
        self.master.grm.board.redraw_entities()  # remove crown
        self.master.grm.update_stats(player)

    def display_add_altar(self, player, altar):
        disp_str = altar.NAME if altar.is_hidden else altar.text
        print('\n%s received %s' % (player.NAME, disp_str))
        if not altar.is_hidden:
            altar.graphic.switch_to_unused()
        self.master.grm.add_altar(player, altar)
        self.master.grm.board.redraw_entities()  # remove altar

    def display_add_hero(self, player, hero):
        print('\n%s drafted hero %s' % (player.NAME, hero.NAME))
        self.master.grm.add_hero_card(hero)

    def display_purchase_phase(self, player):
        print('\nMONEY remaining: %i' % player.money)
        self.master.grm.update_money(player.index)

    def display_influence_text(self):
        print('\nChoose one die, and set it to any value '
              '(other die is placed in Spent Pool)')

    def display_move_selection(self, hero, max_move):
        print('\nMove the %s up to %i spaces' % (hero.NAME, max_move))

    def display_sacrifice_fail(self):
        print('\nSACRIFICE roll failed. Discard a die to make it succeed?')
        print('Choose a die to DISCARD, or use any other input to continue'
              ' without discarding')

    def display_valiant_charge(self, roll, required, i=None, n=None):
        progress_str = '' if i is None else ' (%i/%i)' % (i+1, n)
        if roll < required[0]:
            self.latest_info = 'VALIANT CHARGE (<%i): FAIL' % required[0]
            print('\nVALIANT CHARGE (<%i): Roll failed'
                  % required[0])
        elif roll < required[1]:
            self.latest_info = ('VALIANT CHARGE (%i-%i): Once, HIT or COPY%s'
                                % (required[0], required[1]-1, progress_str))
            print('\nVALIANT CHARGE (>=%i, <%i): Once, HIT or COPY'
                  % (required[0], required[1]))
        elif roll < required[2]:
            self.latest_info = ('VALIANT CHARGE (%i-%i): Twice, HIT or COPY%s'
                                % (required[1], required[2]-1, progress_str))
            print('\nVALIANT CHARGE (>=%i, <%i): Twice, HIT or COPY'
                  % (required[1], required[2]))
        else:
            self.latest_info = ('VALIANT CHARGE (%i+): Three times, HIT or COPY%s'
                                % (required[2], progress_str))
            print('\nVALIANT CHARGE (>=%i): Three times, HIT or COPY'
                  % required[2])

    def display_swift_attack(self, i, max_moves, has_hit):
        self.latest_info = ('SWIFT ATTACK: Move %i of %i. Hit used? %s'
                            % (i+1, max_moves, has_hit))
        print('\n%s' % self.latest_info)

    def display_hero_to_hit(self):
        print('\nSelect a hero to hit. Any other selection postpones this hit')

    def display_swift_search(self, i, has_hit):
        print('\nSWIFT SAERCH: Move %i of 3. Collect used? %s' % (i+1, has_hit))

    def display_artifact_to_collect(self):
        print('\nSelect an artifact to collect. Any other selection postpones'
              ' this collection')

    def display_gift_of_the_nile(self, i, max_moves):
        print('\nGIFT OF THE NILE: Up to three times, move a hero one space'
              ' (%i of %i)' % (i+1, max_moves))
        self.latest_info = 'GIFT OF THE NILE: Move (%i/%i)' % (i+1, max_moves)

    def display_fortitude_text(self):
        print('\nChoose one die, and set it to any value')

    def display_versatile_skills(self, i):
        print('\nVERSATILE SKILLS (%i of 2): Use the minor power of any\n'
              'hero drafted this game. You may not use the same minor power \n'
              'more than once per turn.' % (i+1))# Subtract 1 from all die rolls.' % (i+1))
        self.latest_info = 'VERSATILE SKILLS: Power (%i/2)' % (i+1)

    def display_revive_hero(self, hero):
        print('\nHero %s has spawned at position %s!'
              % (hero.NAME, hero.position))
        hero.hero_card_graphic.children['life'][0].set_text(
            '%i/%i' % (hero.health, hero.BASE_HEALTH))
        self.master.grm.board.redraw_entities()  # show hero
        self.master.grm.update_money(hero.player.index)

    def display_game_end(self, show_winner=True):

        if show_winner:
            self.master.grm.play_game_over()
            print('\n------ GAME OVER ------')
            print('Winner:           %s' % self.master.winner.NAME)
            print('Completed Rounds: %i' % (self.master.round - 1))
        print('--- PLAYER STATS ---')
        for player in self.master.player_list:
            (true_vp, crown_pts, maj_r_pts,
             min_r_pts, hits_pts, dt_pts) = player.calculate_true_vp()
            print('Player: %s' % player.NAME)
            print('    VP:                     %i' % player.victory_points)
            print('    Crowns (points):        %i (%i)'
                  % (len(player.crowns), crown_pts))
            print('    Major Rewards (points): %i (%i)'
                  % (len(player.major_rewards), maj_r_pts))
            print('    Minor Rewards (points): %i (%i)'
                  % (len(player.minor_rewards), min_r_pts))
            print('    Stashed hits (points):  %i (%i)'
                  % (player.successful_hits, hits_pts))
            print('    Death tokens (points):  %i (%i)'
                  % (player.death_tokens, dt_pts))
            print('    Victory tokens:         %i/%i'
                  % (player.victory_tokens, self.master.VICTORY_TOKENS_TO_END))

    def display_discard_die(self, i=None, tot=None):
        progress_str = ' (%i/%i)' % (i, tot) if i is not None else ''
        print('\nChoose a die, and move it into your spent pool%s:' % progress_str)

    def display_dice_move(self, player):
        print('\nPlayer %s: Move a die from your Spent Pool to your Ready Pool.'
              % player.NAME)

    def display_flipper(self, i, tot):
        info = 'FLIPPER ATTACK (%i/%i)' % (i, tot)
        self.latest_info = (info if self.latest_info is None
                            else '%s\n%s' % (self.latest_info, info))
        progress_str = ' (%i/%i)' % (i, tot) if i is not None else ''
        print('\nChoose a hero and then a target for this Flipper attack%s:' % progress_str)

    def display_flipper_result(self, result):
        success_str = '\nFlip SUCCESS. You are an Amazing flipper.'
        fail_str = '\nFlip FAILED. You need to practice your flipping.'
        if not result:
            self.master.grm.play_fail()
        print(success_str if result else fail_str)
        self.latest_info = 'Flip SUCCESS' if result else 'FLip FAILED'

    def display_player_dice(self, player=None):
        if player is None:
            player = self.master.player_list[self.master.player_idx]
        print('\nPlayer %s all dice:' % player.NAME)
        print('Ready Pool:')
        for die in player.ready_pool:
            print('    %s' % die.text)
        print('Purchase Pool:')
        for die in player.purchase_pool:
            print('    %s' % die.text)
        print('Spent Pool:')
        for die in player.spent_pool:
            print('    %s' % die.text)
        print('Bag:')
        bag_copy = [die for die in player.dice_bag]
        random.shuffle(bag_copy)
        for die in bag_copy:
            print('    %s' % die.text)

    def display_hero_hp(self):
        print('\nAll Heroes\' health remaining:')
        s1 = 'Player'
        s2 = 'Hero'
        s3 = 'Health Remaining'
        width = 1 + max([len(player.NAME) for player in self.master.player_list]
                        + [len(s3)])
        print('%s%s%s' % (s1.ljust(width), s2.ljust(width), s3.ljust(width)))
        print(''.join(['-'] * 3 * width))
        for player in self.master.player_list:
            for hero in player.heroes:
                print('%s%s%s' % (player.NAME.ljust(width),
                                  hero.NAME.ljust(width),
                                  str(hero.health).ljust(width)))

    def display_game_end_stats(self):
        print('\nCurrent Round: %i' % self.master.round)
        for player in self.master.player_list:
            (est_vp, crown_pts, maj_r_pts,
             min_r_pts, hits_pts, dt_pts) = player.calculate_est_vp()
            print('\nPlayer: %s' % player.NAME)
            print('    VP (est.):                   %i' % est_vp)
            print('    Crowns (points):             %i (%i)'
                  % (len(player.crowns), crown_pts))
            print('    Major Rewards (est. points): %i (%i)'
                  % (len(player.major_rewards), maj_r_pts))
            print('    Minor Rewards (est. points): %i (%i)'
                  % (len(player.minor_rewards),  min_r_pts))
            print('    Stashed hits (points):       %i (%i)'
                  % (player.successful_hits, hits_pts))
            print('    Death tokens (points):       %i (%i)'
                  % (player.death_tokens, dt_pts))
            print('    Victory tokens:              %i/%i'
                  % (player.victory_tokens, self.master.VICTORY_TOKENS_TO_END))

        will_end = True in [player.ends_game()
                            for player in self.master.player_list]
        end_str = 'NO' if not will_end else 'YES'
        print('\nGame-end condition is met: %s' % end_str)

    def display_failed_roll_opotions(self):
        player = self.master.player_list[self.master.player_idx]
        failed_roll_actions = [action for action in player.get_actions()
                               if action.PHASE=='FAILED_ROLL']
        print('\nFailed roll actions:')
        for action in failed_roll_actions:
            if not action.is_hidden:
                print('    %s' % action.text)

    def display_all_blessings(self):
        player = self.master.player_list[self.master.player_idx]
        print('\nPlayer %s Blessings:' % player.NAME)
        for blessing in player.blessings:
            print('    %s' % blessing.text)
        for blessing in player.used_blessings:
            print('    (USED) %s' % blessing.text)

    def display_all_artifacts(self):
        player = self.master.player_list[self.master.player_idx]
        print('\nPlayer %s Artifacts:' % player.NAME)
        for artifact in player.artifacts:
            disp_str = artifact.NAME if artifact.is_hidden else artifact.text
            print('    %s' % disp_str)
        for artifact in player.used_artifacts:
            print('    (USED) %s' % artifact.text)

    def display_all_tokens(self):
        player = self.master.player_list[self.master.player_idx]
        print('\nPlayer %s Tokens:' % player.NAME)
        for token in player.tokens:
            print('    %s' % token.text)

    def display_all_altars(self):
        player = self.master.player_list[self.master.player_idx]
        print('\nPlayer %s Altars:' % player.NAME)
        for altar in player.altars:
            disp_str = altar.NAME if altar.is_hidden else altar.text
            print('    %s' % disp_str)
        for altar in player.used_altars:
            print('    (USED) %s' % altar.text)

    def display_all_consumables(self):
        self.display_all_artifacts()
        self.display_all_blessings()
        self.display_all_tokens()
        self.display_all_altars()

    def display_hero_info(self):
        player = self.master.player_list[self.master.player_idx]
        print('\nPlayer %s hero base stats:' % player.NAME)
        for hero in player.heroes:
            print('Hero: %s' % hero.NAME)
            print('    Base Health: %i' % hero.BASE_HEALTH)
            print('    Attack:      %i' % hero.RED)
            print('    Search:      %i' % hero.BLUE)
            print('    Move:')
            print('         roll: | 1 | 2 | 3 | 4 | 5 | 6 |')
            print('        tiles: | %i | %i | %i | %i | %i | %i |'
                  % (hero.MOVES[0], hero.MOVES[1], hero.MOVES[2],
                     hero.MOVES[3], hero.MOVES[4], hero.MOVES[5]))
            print('    Minor Power: %s' % hero.minor_power.text)
            print('    Major Power: %s' % hero.major_power.text)

    def display_money(self):
        player = self.master.player_list[self.master.player_idx]
        addl_str = (' (+%i)' % player.calculate_income()
                    if not player.in_purchase_phase else '')
        print('\nPlayer %s money: %i%s'
              % (player.NAME, player.money, addl_str))

    def display_all_players_dice(self):
        for player in self.master.player_list:
            self.display_player_dice(player)

    def display_start_message(self):
        print(self.START_MESSAGE)

    def display_server_message(self, message):
        print(message)

    def display_singleplayer(self):
        print('\n[SERVER] No server found. Mode: SINGLEPLAYER')

    def display_consume(self, obj, n=None):
        n_str = '' if n is None else '%i ' % n
        print('\nPlayer %s used up %s%s' % (obj.player.NAME, n_str, obj.text))
        if isinstance(obj, Token):
            obj.graphic.set_counter()
        elif (
            isinstance(obj, Artifact)
            or isinstance(obj, Altar)
            or isinstance(obj, Blessing)
        ):
            # Change the graphic from the "unused" version to the "used" version
            obj.graphic.switch_to_used()

            # Handle case where Templar uses spend blessings to move. Awkward.
            if isinstance(obj, Blessing) and obj.PURCHASER:
                self.master.grm.update_money(obj.player.index)

    def display_determined_attack(self):
        print('\nYou may use any of your blessings to move the TEMPLAR one space')

    def display_arcane_volley(self, i, n_hits):
        self.latest_info = 'ARCANE VOLLEY (%i/%i)' % (i+1, n_hits)
        print('\n%s' % self.latest_info)

    def display_bow_of_power(self, i, required, range):
        range_str = '-'.join([str(r) for r in range[i]])
        self.latest_info = ('BOW OF POWER (%i/%i) (Range: %s; Roll=%i)'
                            % (i+1, len(required), range_str, required[i]))
        print('\n%s' % self.latest_info)

    def display_fervent_worship(self, i, n_blessings):
        self.latest_info = 'FERVENT WORSHIP (%i/%i)' % (i+1, n_blessings)
        print('\nFERVENT WORSHIP: Take a blessing (%i/%i)' % (i+1, n_blessings))

    def display_adept_attack(self):
        print('\nADEPT ATTACK: Re-use an artifact you\'ve used this game')

    def display_pillage(self, i, n_searches):
        self.latest_info = 'PILLAGE (%i/%i)' % (i+1, n_searches)
        print('\nPILLAGE: SEARCH ARTIFACT (%i/%i)' % (i+1, n_searches))

    def display_gain_money(self, n, player):
        print('\nPlayer %s gained $%i!' % (player.NAME, n))
        self.master.grm.update_money(player.index)
        # print('\nPlayer %s gained $%i! Money: %i'i
        #       % (player.NAME, n, player.money+player.calculate_money()))

    def display_spend_money(self, n, player):
        print('\nPlayer %s spent $%i' % (player.NAME, n))
        self.master.grm.update_money(player.index)

    def display_move_die(self, die, mv_from, mv_to):
        print('Player %s: Moved %s die from %s to %s'
              % (die.player.NAME, die.NAME, mv_from, mv_to))
        self.master.grm.move_die(die, mv_from, mv_to)
        self.master.grm.update_money(die.player.index)

    def display_discount_and_money(self, player):
        self.master.grm.update_dice_store(player)
        self.master.grm.update_money(player.index)

    def display_attach_heal_altar(self, hero, heal_altar):
        self.master.grm.move_heal_altar_to(heal_altar, hero)
        #hero.hero_card_graphic.add_heal_altar(heal_altar)
        #self.master.grm.remove_altar()

    def display_spend_heal_altar(self, hero, heal_altar):
        hero.hero_card_graphic.use_heal_altar(heal_altar)

    def display_hero_spawn(self, hero):
        self.latest_info = 'SPAWNING hero: %s' % hero.NAME
        print('\n%s' % self.latest_info)

    def display_rain_of_fire(self, i, n_hits):
        self.latest_info = 'RAIN OF FIRE (%i/%i)' % (i+1, n_hits)
        print('\n%s' % self.latest_info)

    def display_range(self, target_info, targeting=False, color=None):
        """
        Hihghlight the board tiles in range in cyan. Ignores the "target
        valididy function" of the target info object; shows ALL tiles reachable
        using the rest of the range rules. Returns the list of tiles, though
        this isn't currently used anywhere. Does nothing if the input target_info
        is None.
        :param target_info:
        :return:
        """
        if target_info is None:
            tiles = []
        else:
            new_validity = lambda x: (True, None)
            ti = TargetingInfo(
                position=target_info.position,
                range_list=target_info.range,
                target_validity=new_validity,
                linear=target_info.linear,
                los=target_info.los,
                wrap=target_info.wrap,
                hero=target_info.hero
            )
            valid_targets = self.master.board.get_valid_targets(ti)
            tiles = [t[0] for t in valid_targets]
            self.master.grm.board.show_range(tiles,
                                             targeting=targeting,
                                             color=color)
        return tiles  # can maybe use this later for better efficiency

    def display_stand_united(self):
        info_str = '\nChoose an adjacent allied hero and use their MINOR POWER'
        self.latest_info = 'STAND UNITED%s' % info_str
        print(info_str)

    def clear_displayed_range(self):
        self.master.grm.board.clear_range(redraw=True)

    def clear_displayed_targets(self):
        self.master.grm.board.clear_targets(redraw=True, and_numbers=True)
