"""What the player can switch off: shared by the whole game, and saved."""
import highscore

NAMES = {'shake': 'Shake and rumble', 'flashing': 'Flashing', 'hints': 'Hints', 'music': 'Music', 'numbers': 'Damage numbers', 'clock': 'Round clock'}
_off = set()

def on(name):
    return name not in _off

def toggle(name):
    _off.symmetric_difference_update({name})
    highscore.save_options(sorted(_off))

def load():
    _off.clear()
    _off.update(name for name in highscore.load_options() if name in NAMES)
