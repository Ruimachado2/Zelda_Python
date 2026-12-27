# Development notes

## Setup
```
python -m venv .venv
.venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python code/main.py
```
Developed with Python 3.12 and pygame-ce 2.5.9 on Windows. Not tried on macOS or Linux.

## How the changes were tested
Changes were run headless (SDL's dummy video and audio drivers) with scripted key presses and behaviour checks.
The most useful checks are now an automated suite in `tests/`. It needs no window or sound and nothing beyond `requirements.txt`:
```
python -m unittest discover -s tests
```
It runs on a fake clock, so timing is the same on every machine. There is no CI.

Not covered: playing by hand, hearing the audio, difficulty and balance.

## Known limitations
- Weapon hits use a monster's image rectangle. The raccoon's image is 240×240, so it can be hit from noticeably further away than it looks or moves.
- Monsters notice the player by distance alone, including through walls.
- The path search reaches 16 tiles from the player and ignores other monsters.
- The weapon stays on screen behind the victory banner if the last hit ends the game.
- After dying, the level restarts straight away without returning to the title screen.
- Music keeps playing while paused.
- The heal, flame, aura and sparkle effects and some sounds are not used yet.
