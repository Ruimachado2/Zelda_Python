"""An extra goal in each round after the first, worth points if it is met when the round is won."""
from settings import *
from support import clock_time

# a limit can be broken; anything else has to be reached. Each has a text, a check, and a short state for the screen
CHALLENGES = (
    ('Get hit at most 5 times', True, lambda level: level.player.hits_taken <= 5,
     lambda level: f'HITS {level.player.hits_taken} OF 5'),
    ('Dodge through 3 attacks', False, lambda level: level.player.dodged_attacks >= 3,
     lambda level: f'DODGED {min(level.player.dodged_attacks, 3)} OF 3'),
    ('Cast no spells', True, lambda level: level.player.spells_cast == 0,
     lambda level: 'NO SPELLS'),
    ('Defeat 3 monsters in quick succession', False, lambda level: level.best_combo >= 3,
     lambda level: f'QUICK KILLS {3 if level.best_combo >= 3 else level.current_combo()} OF 3'),
    ('Win within 5 minutes', True, lambda level: level.play_time <= 300,
     lambda level: f'TIME {clock_time(max(0, 300 - int(level.play_time)))}'),
    ('Land 10 finishing blows', False, lambda level: level.player.finishers >= 10,
     lambda level: f'FINISHERS {min(level.player.finishers, 10)} OF 10'),
    ('Hit 3 flames back', False, lambda level: level.player.returned_flames >= 3,
     lambda level: f'RETURNED {min(level.player.returned_flames, 3)} OF 3'),
    ('Surprise 4 monsters that have not noticed you', False, lambda level: level.player.sneak_attacks >= 4,
     lambda level: f'SURPRISED {min(level.player.sneak_attacks, 4)} OF 4'),
    ('Defeat monsters with 3 different weapons in hand', False, lambda level: len(level.weapons_used) >= 3,
     lambda level: f'WEAPONS {min(len(level.weapons_used), 3)} OF 3'),
    ('Land 5 swings right after a dodge', False, lambda level: level.player.dash_strikes >= 5,
     lambda level: f'DASH STRIKES {min(level.player.dash_strikes, 5)} OF 5'),
    ('Find the hidden chest', False, lambda level: level.chest.opened,
     lambda level: 'CHEST FOUND' if level.chest.opened else 'FIND THE CHEST'),
    ('Strike 3 monsters with one thunder', False, lambda level: level.best_thunder >= 3,
     lambda level: f'BEST THUNDER {min(level.best_thunder, 3)} OF 3'),
    ('Knock 5 monsters into scenery', False, lambda level: level.slams >= 5,
     lambda level: f'KNOCKED {min(level.slams, 5)} OF 5'),
    ('Never fall below 30% of your health', True, lambda level: level.lowest_health >= 0.3,
     lambda level: f'LOWEST HEALTH {level.lowest_health:.0%}'),
    ('Defeat 2 monsters with explosions or lightning', False, lambda level: level.hazard_kills >= 2,
     lambda level: f'EXPLOSIONS {min(level.hazard_kills, 2)} OF 2'),
    ('Win without the healing pool', True, lambda level: level.spring.full,
     lambda level: 'POOL NOT USED'),
)

class Challenge:
    def __init__(self, level):
        self.level = level
        self.text, self.limit, self.check, self.short = CHALLENGES[(level.round_number - 2) % len(CHALLENGES)]

    def met(self):
        return self.check(self.level)

    def progress(self):
        """A few words for the screen, and their colour."""
        if self.met():
            return self.short(self.level), 'white' if self.limit else '#9dff7a'
        return ('CHALLENGE MISSED', '#777777') if self.limit else (self.short(self.level), 'white')

    def describe(self):
        state = ('' if self.met() else ' - missed') if self.limit else (' - done' if self.met() else '')
        return f'Challenge: {self.text}{state}'
