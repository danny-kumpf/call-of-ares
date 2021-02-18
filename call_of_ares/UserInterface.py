from call_of_ares.misc.Reward import Reward
import copy


class UserInterface:
    def __init__(self, master):
        self.master = master

    def prompt_action(self, valid_actions, cancel_effect=None):
        """

        :param valid_actions: List of Actions from which to select
        :return:
            None if user cancels, else an integer index into the action list
        """
        print('Available Actions:')
        for idx, c in enumerate(valid_actions):
            print('    %i: %s' % (idx, c.text))
        raw_input = input('Select an Action: ')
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

        # Display the targets graphically
        self.master.graphics_master.display_targets(targets)

        print('Available Targets:')
        for idx, target in enumerate(targets):
            name = 'None' if target[1] is None else target[1].NAME
            print('    %i: Entity: %s | Position: %s'
                  % (idx, name, target[0]))
        raw_input = input('Select a target: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(targets)),
            cancel_effect,
            self.prompt_target,
            *[targets, cancel_effect]  # *args for re-calling this function
        )

        # clear the graphical targets
        self.master.graphics_master.update_board()

        return validated_input

    def prompt_hero(self, heroes, cancel_effect=None):
        """
        Ask the player what hero they want to use
        :return:
        """
        targets = [[hero.position, hero] for hero in heroes]
        self.master.graphics_master.display_targets(targets)

        print('Available Heroes:')
        for idx, target in enumerate(heroes):
            print('    %i: %s' % (idx, heroes[idx].NAME))
        raw_input = input('Select a hero: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(heroes)),
            cancel_effect,
            self.prompt_hero,
            *[heroes, cancel_effect]  # *args for re-calling this function
        )

        self.master.graphics_master.update_board()

        return validated_input

    def prompt_reward(self, blessings, cancel_effect=None):
        """
        Ask the player if they want a blessing or a Minor Reward
        :return:
        """
        print('Available Rewards:')
        print('    0: Minor Reward')
        for bdx, blessing in enumerate(blessings):
            print('    %i: %s' % (bdx+1, blessing.text))
        raw_input = input('Select a reward: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(blessings)+1),
            cancel_effect,
            self.prompt_reward,
            *[blessings, cancel_effect]  # *args for re-calling this function
        )

        return validated_input

    def prompt_blessing(self, blessings, cancel_effect=None):
        """
        Ask the player if they want a blessing or a Minor Reward
        :return:
        """
        print('Available Blessings:')
        for bdx, blessing in enumerate(blessings):
            print('    %i: %s' % (bdx, blessing.text))
        raw_input = input('Select a blessing: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(blessings)),
            cancel_effect,
            self.prompt_blessing,
            *[blessings, cancel_effect]  # *args for re-calling this function
        )

        return validated_input

    def prompt_spend(self, dice_store, money, buys, cancel_effect=None):
        """
        """
        print('-- Purchasing Phase --')
        print('Money available: %i (%i buys remaining)' % (money, buys))
        print('Available Dice:')
        for idx, die in enumerate(dice_store):
            print('    %i: %s ($%i, %i remaining)'
                  % (idx, die.NAME, die.PURCHASE_COST,
                     self.master.num_dice_left[die.NAME]))
        raw_input = input('Select a die to buy: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(dice_store)),
            cancel_effect,
            self.prompt_spend,
            *[dice_store, money, buys, cancel_effect]
        )

        return validated_input

    def prompt_die(self, dice, cancel_effect=None):
        print('Available Dice:')
        for idx, die in enumerate(dice):
            print('    %i: %s' % (idx, die.NAME))
        raw_input = input('Select a die: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(dice)),
            cancel_effect,
            self.prompt_die,
            *[dice, cancel_effect]
        )
        return validated_input

    def prompt_set_die(self, die, cancel_effect=None):
        raw_input = input('Set %s die to any value: ' % die.NAME)
        validated_input = self.validate_response(
            raw_input,
            [1, 2, 3, 4, 5, 6],
            cancel_effect,
            self.prompt_set_die,
            *[die, cancel_effect]
        )
        return validated_input

    def prompt_consumable_choice(self, choices, cancel_effect=None):
        print('Choices for this action:')
        for idx in choices:
            print('    %i: %s' % (idx, choices[idx]))
        raw_input = input('Select an option: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(choices)),
            cancel_effect,
            self.prompt_consumable_choice,
            *[choices, cancel_effect]
        )
        return validated_input

    def prompt_non_thresholded_roll(self, die, roll_type, cancel_effect=None):
        modifier_str = ' (+%i)' % die.modifier if die.modifier != 0 else ''
        print('%s roll: %i%s. Accept?' % (roll_type, die.value, modifier_str))
        print('    0: FAIL die (allows use of blessings/tokens)')
        print('    1: Accept die')
        raw_input = input('Accept or FAIL roll: ')
        validated_input = self.validate_response(
            raw_input,
            [0, 1],
            cancel_effect,
            self.prompt_non_thresholded_roll,
            *[die, roll_type, cancel_effect]
        )
        return validated_input

    def prompt_consequential_cancel(self, effect):
        print('Invalid selection. Action will be cancelled.')
        print('Cancelling this action will cause it to %s.'
              ' Do you want to cancel?' % effect)
        print('    0: No, bring me back to the action selection')
        print('    1: Yes, cancel it (any other selection defaults to "yes")')
        return input('Cancel?:')

    def prompt_n_tokens(self, token, cancel_effect=None):
        raw_input = input('Use how many %s?:' % token.NAME)
        validated_input = self.validate_response(
            raw_input,
            range(0, token.num_left+1),
            cancel_effect,
            self.prompt_n_tokens,
            *[token, cancel_effect]
        )
        return validated_input

    def prompt_aoe(self, targets_per_origin, ability_origins, cancel_effect=None):
        targets = [[origin, None] for origin in ability_origins]
        self.master.graphics_master.display_targets(targets)

        print('Available targets depending on location of ability use:')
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

        raw_input = input('Select a group of targets: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(targets_per_origin)),
            cancel_effect,
            self.prompt_aoe,
            *[targets_per_origin, cancel_effect]
        )

        self.master.graphics_master.update_board()
        return validated_input

    def prompt_fortitude(self, player, cancel_effect=None):
        print('Draw 2 dice, or place 2 dice from your spent pool into your ready pool:')
        print('    0: Draw 2 dice')
        spent_strs = [player.spent_pool[idx].text
                      for idx in range(len(player.spent_pool))]
        if len(spent_strs) == 0:
            spent_str = '    1: (No dice in Spent Pool)'
        else:
            print_strs = ['    1: Choose two dice from Spent Pool. Dice:']
            for idx in range(len(spent_strs)):
                print_strs.append('       %s' % spent_strs[idx])
            spent_str = '\n'.join(print_strs)
        print(spent_str)

        raw_input = input('Select an option: ')
        validated_input = self.validate_response(
            raw_input,
            [0, 1],
            cancel_effect,
            self.prompt_fortitude,
            *[player, cancel_effect]
        )
        return validated_input

    def prompt_hero_start(self, targets, hero, cancel_effect=None):
        print('Player %s: Place the hero %s into one of your start tiles:'
              % (hero.player.NAME, hero.NAME))
        validated_input = self.prompt_target(targets, cancel_effect)
        return validated_input

    def prompt_player_name(self, n):
        return input('Name of Player %i: ' % n)

    def prompt_hero_draft(self, player, hero_names, cancel_effect=None):

        print('Player %s: Draft a hero.\nAvailable heroes:' % player.NAME)
        for idx, hero_name in enumerate(hero_names):
            print('    %i: %s' % (idx, hero_name))
        raw_input = input('Select a hero: ')
        validated_input = self.validate_response(
            raw_input,
            range(len(hero_names)),
            cancel_effect,
            self.prompt_hero_draft,
            *[player, hero_names, cancel_effect],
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
        """

        try:
            assert(int(user_input) in valid_inputs)

            # Valid selection. Return the user selection.
            validated_input = int(user_input)
        except (ValueError, AssertionError):
            if cancel_effect is not None:
                if cancel_effect == 'FORCE':
                    selected = '0'
                    self.display_forced_redo(valid_inputs)
                else:
                    selected = self.prompt_consequential_cancel(cancel_effect)
                if selected == '0':
                    # Invalid selection, cancelling has an effect, and user
                    # wants to re-do it
                    validated_input = calling_fn(*args)
                else:
                    # Invalid selection, cancelling has an effect, but the
                    # user is OK with that
                    self.display_cancel()
                    validated_input = None
            else:
                # Invalid selection, but no effect of cancelling
                self.display_cancel()
                validated_input = None
        return validated_input

    def display_cancel(self):
        print('Canceled action: Invalid selection.')

    def display_forced_redo(self, options):
        print('Invalid selection. Select from: %s' % list(options))

    def display_add_die(self, player, die):
        print('%s received a %s die!' % (player.NAME, die.NAME))

    def display_remove_die(self, player, die):
        print('%s lost a %s die' % (player.NAME, die.NAME))

    def display_turn_start(self, player):
        print('--- CURRENT PLAYER: %s (%s) ---' % (player.NAME, player.color))

    def display_move(self, hero, origin, destination):
        print('Moved %s from %s to %s' % (hero.NAME, origin, destination))
        self.master.graphics_master.update_board()

    def display_roll(self, die, roll_type, required, success):
        modifier_str = ' (+%i)' % die.modifier if die.modifier != 0 else ''
        required_str = 'Required: %i; ' % required if required > 0 else ''
        success_str = 'SUCCESS' if success else 'FAIL'
        print('%s roll: %s%s (%s%s)'
              % (roll_type, die.value, modifier_str, required_str, success_str))

    def display_take_damage(self, hero):
        print('Hero %s was hit! Health remaining: %i -> %i'
              % (hero.NAME, hero.health+1, hero.health))

    def display_heal(self, hero, orig_hp):
        print('Hero %s was healed! Health remaining: %i -> %i'
              % (hero.NAME, orig_hp, hero.health))

    def display_hero_death(self, hero):
        print('Hero killed: %s' % hero.NAME)
        self.master.graphics_master.update_board()  # remove dead hero

    def display_add_artifact(self, player, artifact):
        print('%s picked up Artifact: %s' % (player.NAME, artifact.text))
        self.master.graphics_master.update_board()  # remove artifact

    def display_no_targets(self):
        print('No valid targets for this action')

    def display_dice_draw(self, player, dice_list):
        print('%s drew the following dice:' % player.NAME)
        for die in dice_list:
            print('    %s' % die.NAME)

    def display_gain_tokens(self, player, n, token_name):
        print('%s received %i %s!' % (player.NAME, n, token_name))

    def display_available_blessings(self):
        print('Available Blessings:')
        for blessing in self.master.available_blessings:
            print('%s' % blessing.text)

    def display_add_blessing(self, player, blessing):
        print('%s received %s' % (player.NAME, blessing.text))

    def display_add_reward(self, player, reward):
        print('%s received a %s Reward! Points: %i'
              % (player.NAME, reward.type, reward.points))

    def display_add_crown(self, player, crown):
        print('%s received a Crown! Points: %i' % (player.NAME, crown.points))
        self.master.graphics_master.update_board()  # remove crown

    def display_add_altar(self, player, altar):
        print('%s received %s' % (player.NAME, altar.text))
        self.master.graphics_master.update_board()  # remove altar

    def display_add_hero(self, player, hero):
        print('%s drafted hero %s' % (player.NAME, hero.NAME))

    def display_purchase_phase(self, player):
        print('MONEY remaining: %i' % player.money)
        print('BUYS remaining: %i' % player.buys)

    def display_bow_of_power(self, hero):
        if hero.moved_this_turn:
            print('%s has moved this turn. '
                  'BOW OF POWER will be a single attack' % hero.NAME)
        else:
            print('%s has NOT moved this turn. '
                  'BOW OF POWER will be a double attack' % hero.NAME)

    def display_influence_text(self):
        print('Choose one die, and set it to any value '
              '(other die is placed in Spent Pool)')

    def display_move_selection(self, hero, max_move):
        print('Move the %s up to %i spaces' % (hero.NAME, max_move))

    def display_sacrifice_fail(self):
        print('SACRIFICE roll failed. Discard a die to make it succeed?')
        print('Choose a die DISCARD, or use any other input to continue'
              ' without discarding')

    def display_valiant_charge(self, roll, required):
        if roll < required[0]:
            print('VALIANT CHARGE (<%i): Roll failed'
                  % required[0])
        elif roll < required[1]:
            print('VALIANT CHARGE (>=%i, <%i): Collect an artifact OR hit a hero'
                  % (required[0], required[1]))
        elif roll < required[2]:
            print('VALIANT CHARGE (>=%i, <%i): Collect an artifact AND hit a hero'
                  % (required[1], required[2]))
        else:
            print('VALIANT CHARGE (>=%i): Twice, Collect an artifact or hit a hero'
                  % required[2])

    def display_swift_attack(self, i, has_hit):
        print('SWIFT ATTACK: Move %i of 3. Hit used? %s' % (i+1, has_hit))

    def display_hero_to_hit(self):
        print('Select a hero to hit. Any other selection cancels this hit')

    def display_gift_of_the_nile(self, i):
        print('GIFT OF THE NILE: Up to two times, move a hero one space'
              ' (%i of 2)' % (i+1))

    def display_fortitude_text(self):
        print('Choose one die, and set it to any value')

    def display_revive_hero(self, hero):
        print('Hero %s has spawned at position %s!'
              % (hero.NAME, hero.position))
        self.master.graphics_master.update_board()  # show hero

    def display_game_end(self):
        print('------ GAME OVER ------')
        print('Winner: %s' % self.master.winner.NAME)
        print('--- PLAYER STATS ---')
        for player in self.master.player_list:
            print('Player: %s' % player.NAME)
            print('    VP:                     %i' % player.victory_points)
            print('    Crowns (points):        %i (%i)'
                  % (len(player.crowns),
                     sum([c.points for c in player.crowns])))
            print('    Minor Rewards (points): %i (%i)'
                  % (len(player.minor_rewards),
                     sum([r.points for r in player.minor_rewards])))
            print('    Major Rewards (points): %i (%i)'
                  % (len(player.major_rewards),
                     sum([r.points for r in player.major_rewards])))
            print('    Death tokens (points):  %i (%i)'
                  % (player.death_tokens, -2*player.death_tokens))

    def display_discard_die(self, i=None, tot=None):
        progress_str = ' (%i/%i)' % (i, tot) if i is not None else ''
        print('Choose a die, and move it into your spent pool%s:' % progress_str)

    def display_dice_move(self, player):
        print('Player %s: Move a die from your Spent Pool to your Ready Pool.'
              % player.NAME)

    def display_flipper(self, i=None, tot=None):
        progress_str = ' (%i/%i)' % (i, tot) if i is not None else ''
        print('Choose a hero and then a target for this Flipper attack%s:' % progress_str)

    def display_flipper_result(self, result):
        success_str = 'Flip SUCCESS. You are an Amazing flipper.'
        fail_str = 'Flip FAILED. You need to practice your flipping.'
        print(success_str if result else fail_str)
