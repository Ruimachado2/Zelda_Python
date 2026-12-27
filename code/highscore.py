import json
import math
from settings import DIFFICULTIES, UPGRADES, WEAPONS

PATH = './savegame.json'

def _read():
    try:
        with open(PATH) as file:
            data = json.load(file)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}

def _write(**changes):
    data = _read()
    data.update(changes)
    try:
        with open(PATH, 'w') as file:
            json.dump(data, file)
    except OSError:
        pass # a read-only folder should not stop the game

def load():
    """The best score so far; 0 if there is no usable save file."""
    try:
        return int(_read()['best_score'])
    except (ValueError, KeyError, TypeError, OverflowError):
        return 0

def submit(score):
    """Save the score if it is a new best. Returns True if it was."""
    if score <= load():
        return False
    _write(best_score = score)
    return True

def load_volume():
    volume = _read().get('volume')
    return volume if type(volume) in (int, float) and 0 <= volume <= 1 else 1

def save_volume(volume):
    _write(volume = volume)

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
        whole = type(progress['round']) is int and type(progress['score']) is int
        numbers = [progress['round'], progress['score'], *(progress['upgrades'][name] for name in UPGRADES)]
        usable = (whole and progress['round'] >= 2 and progress['weapon'] in WEAPONS
                  and progress['difficulty'] in DIFFICULTIES
                  and all(type(n) in (int, float) and math.isfinite(n) and n >= 0 for n in numbers)
                  and all(progress['upgrades'][name] > 0 for name in UPGRADES))
    except (KeyError, TypeError):
        return None
    return progress if usable else None
