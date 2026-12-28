"""What the player can switch off: shared by the whole game, and saved."""
import highscore

NAMES = {'shake': 'Shake and rumble', 'flashing': 'Flashing', 'hints': 'Hints', 'music': 'Music', 'numbers': 'Damage numbers', 'clock': 'Round clock',
         'outlines': 'Outlines around monsters',
         'large_text': 'Large hints and news',
         'slow': 'Slower game'}
EXTRAS = {'outlines', 'large_text', 'slow'} # these are off until they are chosen
_changed = set() # names that are not as they were at first

def on(name):
    return (name in _changed) == (name in EXTRAS)

def toggle(name):
    _changed.symmetric_difference_update({name})
    highscore.save_options(sorted(_changed))

def load():
    _changed.clear()
    _changed.update(name for name in highscore.load_options() if name in NAMES)
