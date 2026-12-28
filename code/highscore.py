import json
import math
import os
import time
from settings import DIFFICULTIES, GRADES, MONSTERS, RUNS_KEPT, UPGRADES, UPGRADES_OFFERED, WEAPONS

PATH = './savegame.json'
MOST_SAVED = 10 ** 9 # a saved round with a larger number than this is damaged

def _read():
    try:
        return _open()
    except OSError:
        return {}

def _open(tries = 3):
    """All that is saved. Raises an OSError if the file is there but cannot be opened."""
    try:
        with open(PATH) as file:
            data = json.load(file)
    except FileNotFoundError:
        return {}
    except OSError:
        if tries == 1:
            raise
        time.sleep(0.01) # another program, such as a virus scanner, may hold it for a moment
        return _open(tries - 1)
    except ValueError:
        data = None
    if isinstance(data, dict):
        return data
    try:
        os.replace(PATH, PATH + '.damaged') # keep it: perhaps it can be repaired by hand
    except OSError:
        pass
    return {}

def _write(**changes):
    try:
        data = _open() # if this fails, writing would lose everything else in the file
        data.update(changes)
        # write a new file and swap it in, so a crash halfway cannot damage the old one
        with open(PATH + '.new', 'w') as file:
            json.dump(data, file)
        os.replace(PATH + '.new', PATH)
    except OSError:
        pass # a read-only folder should not stop the game

def load():
    """The best score so far; 0 if there is no usable save file."""
    try:
        return int(_read()['best_score'])
    except (ValueError, KeyError, TypeError, OverflowError):
        return 0

def submit(score, difficulty = 'Normal'):
    """Save the score if it is a new best of all or on its difficulty. Returns True if it was the best of all."""
    bests = load_bests()
    if score >= max(1, bests.get(difficulty, 0)): # also when equal: perhaps it is only known from the list of runs yet
        _write(bests = {**bests, difficulty: score})
    if score <= load():
        return False
    _write(best_score = score)
    return True

def load_bests():
    """The best score on each difficulty; those without one are left out."""
    bests = _read().get('bests')
    if isinstance(bests, dict):
        return {name: bests[name] for name in DIFFICULTIES if type(bests.get(name)) is int and bests[name] > 0}
    # a save from before they were kept apart: the list of runs tells most of it
    found = {}
    for score, _, difficulty in load_runs():
        found[difficulty] = max(score, found.get(difficulty, 0))
    if load() > max(found.values(), default = 0):
        found['Normal'] = load() # of a game that is not on the list, so nobody knows
    return found

def load_runs():
    """The best finished games as [score, round, difficulty], best first."""
    runs = _read().get('runs')
    good = [run for run in runs if type(run) is list and len(run) == 3 and type(run[0]) is int and type(run[1]) is int
            and isinstance(run[2], str) and run[2] in DIFFICULTIES] if type(runs) is list else []
    return sorted(good, key = lambda run: -run[0])[:RUNS_KEPT]

def record_run(score, round_number, difficulty):
    """Add a finished game. Returns its place in the list, or None if it is not on it."""
    run = [score, round_number, difficulty]
    before = load_runs()
    place = 1 + sum(other[0] >= score for other in before)
    if score <= 0 or place > RUNS_KEPT:
        return None
    before.insert(place - 1, run)
    _write(runs = before[:RUNS_KEPT])
    return place

def load_totals():
    """Monsters defeated in all games, by kind."""
    totals = _read().get('totals')
    totals = totals if isinstance(totals, dict) else {}
    return {name: totals[name] if type(totals.get(name)) is int and totals[name] > 0 else 0 for name in MONSTERS}

def add_totals(kills):
    totals = load_totals()
    _write(totals = {name: totals[name] + kills.get(name, 0) for name in totals})

def load_stats():
    """Rounds won, seconds played, bosses defeated and the furthest round, of all games."""
    stats = _read().get('stats')
    stats = stats if isinstance(stats, dict) else {}
    return {name: stats[name] if type(stats.get(name)) is int and stats[name] > 0 else 0 for name in ('rounds', 'seconds', 'bosses', 'furthest')}

def add_stats(won, seconds, round_number, boss = False):
    stats = load_stats()
    _write(stats = {'rounds': stats['rounds'] + bool(won), 'seconds': stats['seconds'] + int(seconds),
                    'bosses': stats['bosses'] + bool(boss), 'furthest': max(stats['furthest'], round_number)})

def load_deaths():
    """What has defeated the player in all games: how often, by name."""
    deaths = _read().get('deaths')
    return {name: count for name, count in deaths.items() if type(count) is int and count > 0} if isinstance(deaths, dict) else {}

def add_death(cause):
    deaths = load_deaths()
    _write(deaths = {**deaths, cause: deaths.get(cause, 0) + 1})

def load_fastest():
    """The quickest win of a round on each difficulty, in seconds; those without a win are left out."""
    times = _read().get('fastest')
    times = times if isinstance(times, dict) else {}
    return {name: times[name] for name in DIFFICULTIES if type(times.get(name)) is int and times[name] >= 0}

def submit_time(seconds, difficulty):
    """Save the time of a win if it is the quickest. Returns True if it was."""
    times = load_fastest()
    if seconds >= times.get(difficulty, math.inf):
        return False
    _write(fastest = {**times, difficulty: seconds})
    return True

def load_goals():
    """Names of the long-term goals reached."""
    names = _read().get('goals')
    return [name for name in names if isinstance(name, str)] if type(names) is list else []

def save_goals(names):
    _write(goals = names)

def load_volume():
    volume = _read().get('volume')
    return volume if type(volume) in (int, float) and 0 <= volume <= 1 else 1

def save_volume(volume):
    _write(volume = volume)

def load_music_volume():
    volume = _read().get('music_volume')
    return volume if type(volume) in (int, float) and 0 <= volume <= 1 else 1

def save_music_volume(volume):
    _write(music_volume = volume)

def load_fullscreen():
    return _read().get('fullscreen') is True

def save_fullscreen(full):
    _write(fullscreen = full)

def load_options():
    """Names of the options that were switched, most of them off."""
    names = _read().get('off')
    return [name for name in names if isinstance(name, str)] if type(names) is list else []

def save_options(names):
    _write(off = names)

def load_keys():
    """The keys that the player chose, by move."""
    keys = _read().get('keys')
    return {move: key for move, key in keys.items() if type(key) is int and 0 < key < 2 ** 31} if isinstance(keys, dict) else {}

def save_keys(keys):
    _write(keys = keys)

def load_difficulty():
    """The difficulty chosen last time."""
    name = _read().get('difficulty')
    return name if isinstance(name, str) and name in DIFFICULTIES else 'Normal'

def save_difficulty(name):
    _write(difficulty = name)

def save_progress(progress):
    """Remember the round being played, or forget it with None."""
    _write(progress = progress)

def load_progress():
    """The saved round, or None if there is none or it cannot be used."""
    progress = _read().get('progress')
    try:
        # saves from before an upgrade existed start it at its normal value
        normal = {name: start for name, (_, _, start) in UPGRADES.items()}
        progress['upgrades'] = {**normal, **progress['upgrades']}
        progress.setdefault('difficulty', 'Normal') # older saves
        if progress.get('last_weapon') not in list(WEAPONS):
            progress.pop('last_weapon', None) # nor did they have this
        whole = type(progress['round']) is int and type(progress['score']) is int
        numbers = [progress['round'], progress['score'], *(progress['upgrades'][name] for name in UPGRADES)]
        usable = (whole and progress['round'] >= 2 and progress['weapon'] in WEAPONS
                  and progress['difficulty'] in DIFFICULTIES
                  and all(type(n) in (int, float) and 0 <= n <= MOST_SAVED for n in numbers)
                  and all(progress['upgrades'][name] > 0 or start == 0 for name, start in normal.items()))
    except (KeyError, TypeError, OverflowError):
        return None
    if usable and not (type(progress.get('series', 0)) is int and progress.get('series', 0) >= 0):
        del progress['series']
    if usable and 'so_far' in progress and not _whole_sum(progress['so_far']):
        del progress['so_far']
    if usable and 'offers' in progress and not _whole_win(progress):
        del progress['offers'] # it starts without an upgrade then
    return progress if usable else None

def _whole_sum(so_far):
    """Can the time and the monsters of the rounds before be added to?"""
    return isinstance(so_far, dict) and all(type(so_far.get(name)) is int and 0 <= so_far[name] <= MOST_SAVED for name in ('seconds', 'kills'))

def _whole_win(progress):
    """Can the choice of an upgrade after a won round be shown again?"""
    offers, grade = progress['offers'], progress.get('grade')
    return (type(offers) is list and len(offers) == UPGRADES_OFFERED and all(isinstance(name, str) and name in UPGRADES for name in offers)
            and type(progress.get('swapped')) is bool and isinstance(grade, str) and len(grade) == 1 and grade in GRADES)
