from call_of_ares.abstract.Action import Action


class Consumable(Action):
    def __init__(self, player, master=None):
        super().__init__(player, master=master)

    def consume(self, *args):
        """
        What happens to this consumable right after it is used?
        :return:
        
        """
        pass
