from call_of_ares.graphics.generic.LabeledBoxArray import LabeledBoxArray
from call_of_ares.graphics.generic.BoxWithText import BoxWithText
import call_of_ares.graphics.graphics_constants as gc


class StatsGraphic(LabeledBoxArray):
    """
    Collection of graphics representing the "stats" box
    """
    def __init__(self, grm, size, text_sz, text_clr,
                 header_clr, box_clr, border_w, border_clr, player_idx):
        super().__init__(
            size=size,
            dimensions=(2, 8),
            text='STATS',
            text_sz=text_sz,
            text_clr=text_clr,
            header_clr=header_clr,
            box_clr=box_clr,
            border_w=border_w,
            border_clr=border_clr
        )
        self.grm = grm
        self.master = grm.master
        self.player_idx = player_idx
        self.create_base_stats_graphc()

    def create_base_stats_graphc(self):
        sz = self.get_bounding_rect_size()
        text_sz = (min(sz) - 2)
        bw = 2
        box_clr = self.children['array'][0].BOX_BKG_CLR

        rnd_num = BoxWithText(
            size=sz,
            color=box_clr,
            text='RND: %i' % self.master.round,
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw,
            border_clr=self.children['array'][0].BOX_BKG_CLR
        )
        rnd_num.add_hoverable_description(
            "ROUND NUMBER\n\n"
        )
        self.add(rnd_num, 0, 0, 'rnd')

        N_label = BoxWithText(
            size=sz,
            color=box_clr,
            text='N (VP)',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw,
            border_clr=gc.BLACK
        )
        N_label.add_hoverable_description(
            "NUMBER (ESTIMATED VICTORY POINTS)\n\n"
            "This column shows the number of each item that this player has,"
            " and how many VICTORY POINTS the items collectively are expected"
            " to be worth"
        )
        self.add(N_label, 1, 0)

        vp_icon = BoxWithText(
            size=sz,
            color=box_clr,
            text='VP',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        vp_icon.add_hoverable_description(
            "VICTORY POINTS\n\n"
            "The winner is the player with the most VICTORY POINTS at the end"
            " of the game. The value shown here is the estimated total number"
            " of VICTORY POINTS for this player")
        self.add(vp_icon, 0, 1)

        vp_stat = BoxWithText(
            size=sz,
            color=box_clr,
            text='~0',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        self.add(vp_stat, 1, 1, 'vp')

        crown_icon = BoxWithText(
            size=sz,
            color=box_clr,
            text='C',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        crown_str = ("1st" if self.master.N_CROWNS_BEFORE_VT == 1
                     else "2nd" if self.master.N_CROWNS_BEFORE_VT == 2
                     else "3rd" if self.master.N_CROWNS_BEFORE_VT == 3
                     else "%ith" % self.master.N_CROWNS_BEFORE_VT)
        crown_icon.add_hoverable_description(
            "CROWN\n\n"
            "CROWNs are picked up from the board. Each CROWN is worth a"
            " certain number of victory points, based on that CROWN's position"
            " on the board. Each additional CROWN after your %s"
            " also awards 1 VICTORY TOKEN." % crown_str
        )
        self.add(crown_icon, 0, 2)

        crown_stat = BoxWithText(
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        self.add(crown_stat, 1, 2, 'cn')

        maj_reaward = BoxWithText(
            size=sz,
            color=box_clr,
            text='MR',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        maj_reaward.add_hoverable_description(
            "MAJOR REWARDS\n\n"
            "MAJOR REWARDS are worth 4 or 5 victory points. They are earned"
            " by trading in 4 HIT TOKENS. Each MAJOR REWARD also awards the "
            " player one VICTORY TOKEN."
        )
        self.add(maj_reaward, 0, 3)

        maj_reaward_stat = BoxWithText(
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        self.add(maj_reaward_stat, 1, 3, 'MR')

        min_reward = BoxWithText(
            size=sz,
            color=box_clr,
            text='mR',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        min_reward.add_hoverable_description(
            "MINOR REWARDS\n\n"
            "MINOR REWARDS are worth 2 or 3 victory points. They are awarded "
            " for successful hits on enemy heroes (if a BLESSING is not taken"
            " instead), and for picking up MINOR ALTARS."
        )
        self.add(min_reward, 0, 4)

        min_reward = BoxWithText(
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        self.add(min_reward, 1, 4, 'mR')

        stashed = BoxWithText(
            size=sz,
            color=box_clr,
            text='H',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        stashed.add_hoverable_description(
            "HIT TOKENS\n\n"
            "HIT TOKENS are worth 1 victory point. They are awarded for each"
            " successful hit on an enemy hero. When 4 HIT TOKENS have"
            " accumulated, they are automatically traded in for a MAJOR REWARD"
        )
        self.add(stashed, 0, 5)

        stashed_stat = BoxWithText(
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        self.add(stashed_stat, 1, 5, 'ht')

        death_tokens = BoxWithText(
            size=sz,
            color=box_clr,
            text='DT',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        death_tokens.add_hoverable_description(
            "DEATH TOKENS\n\n"
            "DEATH TOKENS are worth -2 points. One DEATH TOKEN is received each"
            " time one of a player's heroes is killed."
        )
        self.add(death_tokens, 0, 6)

        death_tokens_stat = BoxWithText(
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        self.add(death_tokens_stat, 1, 6, 'dt')

        victory_tokens = BoxWithText(
            size=sz,
            color=box_clr,
            text='VT',
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        victory_tokens.add_hoverable_description(
            "VICTORY TOKENS\n\n"
            "VICTORY TOKENS are not worth any VICTORY POINTS; they are used to"
            " end the game. If any player has at least %i victory tokens at the"
            " start of a new round, the game ends. VICTORY TOKENS are awarded "
            " for each MAJOR REWARD, and for each CROWN after your %s."
            % (self.master.VICTORY_TOKENS_TO_END, crown_str)
        )
        self.add(victory_tokens, 0, 7)

        victory_tokens_stat = BoxWithText(
            size=sz,
            color=box_clr,
            text='0 / %i' % self.master.VICTORY_TOKENS_TO_END,
            text_sz=text_sz,
            text_clr=gc.BLACK,
            border_w=bw
        )
        self.add(victory_tokens_stat, 1, 7, 'vt')

    def update_stats(self):
        if len(self.master.player_list) < self.player_idx:
            pass
        else:
            player = self.master.player_list[self.player_idx]
            (est_vp, crown_pts, maj_r_pts,
             min_r_pts, hits_pts, dt_pts) = player.calculate_est_vp()
            array = self.children['array'][0]
            array.children['rnd'][0].set_text('RND: %i' % self.master.round)
            array.children['vp'][0].set_text('%s' % est_vp)
            array.children['cn'][0].set_text(
                '%i (%i)' % (len(player.crowns), crown_pts))
            array.children['MR'][0].set_text(
                '%i (%s)' % (len(player.major_rewards), maj_r_pts))
            array.children['mR'][0].set_text(
                '%i (%s)' % (len(player.minor_rewards), min_r_pts))
            array.children['ht'][0].set_text(
                '%i (%i)' % (player.successful_hits, hits_pts))
            array.children['dt'][0].set_text(
                '%i (%i)' % (player.death_tokens, dt_pts))
            array.children['vt'][0].set_text(
                '%i / %i' % (player.victory_tokens,
                             self.master.VICTORY_TOKENS_TO_END))

