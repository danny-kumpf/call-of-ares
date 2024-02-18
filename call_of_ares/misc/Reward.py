import random


class Reward:
    def __init__(self, major_or_minor):
        """
        Major and Minor Rewards

        :param maj_min: 'MAJOR' or 'MINOR'
        """

        self.type = major_or_minor
        amount = random.randint(0, 1)
        if self.type == 'MINOR':
            self.points = 2 + amount
        elif self.type == 'MAJOR':
            self.points = 4 + amount
        self.is_hidden = True

    def get_description(self):
        return f"Take a {self.type} reward"