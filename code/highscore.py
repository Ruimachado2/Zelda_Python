import json

PATH = './savegame.json'

def load():
    """The best score so far; 0 if there is no usable save file."""
    try:
        with open(PATH) as file:
            return int(json.load(file)['best_score'])
    except (OSError, ValueError, KeyError, TypeError):
        return 0

def submit(score):
    """Save the score if it is a new best. Returns True if it was."""
    if score <= load():
        return False
    try:
        with open(PATH, 'w') as file:
            json.dump({'best_score': score}, file)
    except OSError:
        pass # a read-only folder should not stop the game
    return True
