"""An extra goal in each round after the first, worth points if it is met when the round is won."""
from settings import *

# a limit can be broken; anything else has to be reached. Each has a text and a check
CHALLENGES = (
    ('Get hit at most 5 times', True, lambda level: level.player.hits_taken <= 5),
    ('Dodge through 3 attacks', False, lambda level: level.player.dodged_attacks >= 3),
    ('Cast no spells', True, lambda level: level.player.spells_cast == 0),
    ('Defeat 3 monsters in quick succession', False, lambda level: level.best_combo >= 3),
    ('Win within 5 minutes', True, lambda level: level.play_time <= 300),
)

class Challenge:
    def __init__(self, level):
        self.level = level
        self.text, self.limit, self.check = CHALLENGES[(level.round_number - 2) % len(CHALLENGES)]

    def met(self):
        return self.check(self.level)

    def describe(self):
        state = ('' if self.met() else ' - missed') if self.limit else (' - done' if self.met() else '')
        return f'Challenge: {self.text}{state}'
