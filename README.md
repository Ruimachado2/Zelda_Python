# Zelda_Python
Zelda-style game made in Python with pygame.

![The player fighting a golden spirit, with a giant raccoon, a hidden chest and a healing pool nearby](docs/screenshot.png)

- Four kinds of monsters with their own behaviour, four bosses, and icy, healing, fiery and stony ones in later rounds
- Five weapons, four spells and a dodge
- Endless rounds with challenges, bounties, hidden chests, exploding barrels, shrines, night, fog and thunderstorms, and a choice of upgrades after each one
- Long-term goals, grades and statistics
- Easy, normal, hard and expert
- Keyboard, with or without mouse buttons, or controller

## About this project
1 - I started this project in 2023 as a fun side quest after finishing university, following Clear Code's Zelda tutorial to learn pygame ([video](https://www.youtube.com/watch?v=QU1pPzEGrqw), [code](https://github.com/clear-code-projects/Zelda)).

2 - It then sat untouched until December 2026. While learning Claude Code and AI coding practices, I came back to it to see how an AI agent would improve the game with little direction. Most of what has been added since the tutorial comes from that experiment.

3 - Later, I plan to take it further under my own direction, to deepen my knowledge of pygame and systems design.

## Run
```
python -m venv .venv
.venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python code/main.py
```

Defeat all the monsters to win the round. Each round makes them stronger, and lets you pick an upgrade.

## Controls
| Key | Action |
| --- | --- |
| Enter | Start, or try again after dying. In menus: do what the marked line says |
| C | Continue the saved round (on the title screen) |
| D | Change the difficulty (on the title screen) |
| S | Best runs (on the title screen) |
| G | Goals (on the title screen) |
| 1, 2 or 3 | Choose an upgrade after winning a round, as do the arrow keys and Enter |
| 4 | See three other upgrades, for 1000 points |
| Arrow keys or WASD | Move. In menus: the arrows move the cursor and turn the help pages |
| Space or left mouse button | Attack |
| Shift or right mouse button | Dodge |
| Mouse in menus | Click on a line to choose it |
| Q or mouse wheel | Next weapon |
| X | The weapon you used before |
| 1 to 5 | Choose a weapon |
| E | Fireball (uses energy) |
| F | Thunder: hits all monsters near you (uses energy) |
| V | Frost: slows all monsters near you (uses energy) |
| R | Heal (uses energy). While paused: start this round again |
| Tab | Map: large, hidden, small |
| M | Turn all sound off or on |
| - and + | Volume |
| , and . | Volume of the music alone |
| H | Help, five pages (on the title and pause screens) |
| T | Title screen (while paused or after dying) |
| O | Options: shake and rumble, flashing, hints, music, damage numbers, the round clock, outlines around monsters, large hints and news, a slower game, and the volume (on the title and pause screens). Press the number of one, or mark it and use Enter, Left or Right |
| K on the options page | Choose other keys for attacking, dodging, the spells and the next weapon |
| P or Esc | Pause (also happens when you switch to another window). Q quits while paused and on the title screen |
| F11 | Fullscreen, remembered for the next time |
| F12 | Save a picture of the screen in the folder `screenshots` |

### Controller
Uses the button layout of an Xbox controller.

| Button | Action |
| --- | --- |
| Left stick or D-pad | Move, also through menus and help pages |
| A | Attack; do what the marked line says in menus |
| B | Dodge; options on the title and pause screens; back |
| X | Fireball; help on the title and pause screens |
| Y | Heal; change the difficulty on the title screen; title screen while paused |
| RT | Thunder |
| LT | Frost |
| RB | Next weapon; best runs on the title screen; start the round again while paused |
| LB | Map: large, hidden, small; goals on the title screen |
| Right stick, pressed | The weapon you used before |
| Start | Start, pause or try again |
| Back | Continue the saved round on the title screen; quit while paused; title screen after dying |
| X, A or B | Choose an upgrade after winning a round: A takes the marked one, at first the second, X the first and B the third. Y shows others |

See [docs/](docs/README.md) for the full documentation.
