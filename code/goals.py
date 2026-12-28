"""Long-term goals, reached once and then kept. They are checked when a round ends or is left, and some during it."""
import highscore

# name in the save file: (text, check)
GOALS = {
    'win'      : ('Win a round', lambda level: level.won()),
    'boss'     : ('Defeat a boss', lambda level: level.won() and level.boss),
    'untouched': ('Win a round without being hit', lambda level: level.won() and level.player.hits_taken == 0),
    'grade'    : ('Win a round from the second on with grade S', lambda level: level.won() and level.round_number > 1 and level.grade() == 'S'),
    'combo'    : ('Defeat 5 monsters in quick succession', lambda level: level.best_combo >= 5),
    'flames'   : ('Hit 5 flames back in one round', lambda level: level.player.returned_flames >= 5),
    'round5'   : ('Win round 5', lambda level: level.won() and level.round_number >= 5),
    'round10'  : ('Win round 10', lambda level: level.won() and level.round_number >= 10),
    'hard'     : ('Win round 3 on hard or expert', lambda level: level.won() and level.round_number >= 3 and level.difficulty in ('Hard', 'Expert')),
    'special'  : ('Defeat an icy, a healing and a fiery monster in one round', lambda level: level.special_kills >= {'icy', 'healing', 'fiery'}),
    'storm'    : ('Let lightning or an explosion defeat a monster', lambda level: level.hazard_kills),
    'no_spells': ('Win a round without casting a spell', lambda level: level.won() and level.player.spells_cast == 0),
    'grade5'   : ('Win round 5 or later with grade S', lambda level: level.won() and level.round_number >= 5 and level.grade() == 'S'),
    'round15'  : ('Win round 15', lambda level: level.won() and level.round_number >= 15),
    'chest'    : ('Find a hidden chest', lambda level: level.chest.opened),
    'thunder'  : ('Strike 5 monsters with one thunder', lambda level: level.best_thunder >= 5),
    'squid'    : ('Defeat a giant squid', lambda level: level.boss and level.boss.name == 'squid' and not level.boss.alive()),
    'expert'   : ('Win round 5 on expert', lambda level: level.won() and level.round_number >= 5 and level.difficulty == 'Expert'),
    'round20'  : ('Win round 20', lambda level: level.won() and level.round_number >= 20),
    'total'    : ('Defeat 1000 monsters in all games', lambda level: sum(highscore.load_totals().values()) >= 1000),
    'bounty'   : ('Win a bounty', lambda level: level.bounty_won),
    'blast'    : ('Defeat 3 monsters with one explosion or lightning', lambda level: level.best_blast >= 3),
    'dodges'   : ('Dodge through 10 attacks in one round', lambda level: level.player.dodged_attacks >= 10),
    'shrine'   : ('Win a round after using the shrine', lambda level: level.won() and level.blessing > 1),
    'series'   : ('Meet 4 challenges in a row', lambda level: level.series >= 4),
}

# those that need no win, and no look at the save file: told as soon as they are reached
EARLY = ('combo', 'flames', 'special', 'storm', 'chest', 'thunder', 'squid',
         'bounty', 'blast', 'dodges')

def reached():
    """The names of the goals reached so far."""
    return [name for name in GOALS if name in highscore.load_goals()]

def check(level, names = tuple(GOALS)):
    """Save what this round has reached. Returns the texts of the new ones."""
    before = reached()
    new = [name for name in names if name not in before and GOALS[name][1](level)]
    if new:
        highscore.save_goals(before + new)
    return [GOALS[name][0] for name in new]
