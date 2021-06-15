from call_of_ares.graphics.LabeledBoxArray import LabeledBoxArray
from call_of_ares.graphics.BoxWithText import BoxWithText


class StatsGraphic(LabeledBoxArray):
    """
    Combination of a single BoxWithText (representing the box header) and
    BoxArray (representing the contents)
    """
    def __init__(self, grm, size, text_sz, text_clr,
                 header_clr, box_clr, border_w, border_clr, player_idx):
        super().__init__(
            grm,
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
        self.player_idx = player_idx
        self.create_base_stats_graphc()

    def create_base_stats_graphc(self):
        sz = self.get_bounding_rect_size()
        text_sz = (min(sz) - 2)
        bw = 2
        box_clr = self.children['array'][0].BOX_BKG_CLR

        rnd_num = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='RND: %i' % self.master.round,
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw,
            border_clr=self.children['array'][0].BOX_BKG_CLR
        )
        self.add(rnd_num, 0, 0, 'rnd')

        N_label = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='N (VP)',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw,
            border_clr=(0, 0, 0)
        )
        self.add(N_label, 1, 0)

        vp_icon = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='VP',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(vp_icon, 0, 1)

        vp_stat = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='~0',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(vp_stat, 1, 1, 'vp')

        crown_icon = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='CN',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(crown_icon, 0, 2)

        crown_stat = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(crown_stat, 1, 2, 'cn')

        maj_reaward = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='MR',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(maj_reaward, 0, 3)

        maj_reaward_stat = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(maj_reaward_stat, 1, 3, 'MR')

        min_reward = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='mR',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(min_reward, 0, 4)

        min_reward = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(min_reward, 1, 4, 'mR')

        stashed = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='Ht',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(stashed, 0, 5)

        stashed_stat = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(stashed_stat, 1, 5, 'ht')

        death_tokens = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='DT',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(death_tokens, 0, 6)

        death_tokens_stat = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='0 (0)',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(death_tokens_stat, 1, 6, 'dt')

        victory_tokens = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='VT',
            text_sz=text_sz,
            text_clr=(0, 0, 0),
            border_w=bw
        )
        self.add(victory_tokens, 0, 7)

        victory_tokens_stat = BoxWithText(
            self.grm,
            size=sz,
            color=box_clr,
            text='0 / %i' % self.master.VICTORY_TOKENS_TO_END,
            text_sz=text_sz,
            text_clr=(0, 0, 0),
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

