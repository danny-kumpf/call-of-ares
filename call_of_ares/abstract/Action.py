class Action:
    def __init__(self, player, master=None, ui=None):
        self.player = player
        if master is None:
            self.master = None if player is None else player.master
        else:
            self.master = master

        if ui is None:
            if self.master is not None:
                self.ui = self.master.ui
            elif self.player is not None:
                self.ui = self.player.ui
            else:
                self.ui = None
        else:
            self.ui = ui

        # Implemented by subclasses
        self.PHASE = None              # 'PLAYER_ACTION', 'FAILED_ROLL'
        self.text = None
        self.is_restricted = False     # True when this action cant be used
        self.is_hidden = False         # True if this action is hidden info
        self.graphic = None

    def use(self, *args, **kwargs):
        self.master.add_resolving(self)
        result = self._use(*args, **kwargs)
        self.master.remove_resolving(self)
        if hasattr(self, 'get_target_info'):
            self.ui.clear_displayed_targets()
        return result

    def _use(self, *args, **kwargs):
        pass

    def set_player(self, player):
        """
        Some actions come without players attached, so we need to set the
        player, master, and ui after instantiation
        :param player:
        :return:
        """
        self.player = player
        self.master = player.master
        self.ui = player.ui

    def transform(self):
        return [self]


