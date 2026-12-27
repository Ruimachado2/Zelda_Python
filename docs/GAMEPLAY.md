# Playing and tuning the game

## Goal
Defeat all 35 monsters to win a round. Your score carries over, and each round makes monsters 25% healthier and stronger. Dying starts a new game. Winning a round quickly earns a time bonus: 3000 points, minus 5 per second. The best score is saved in `savegame.json`.

## Controls
| Key | Action |
| --- | --- |
| Enter | Start, next round, or try again |
| Arrow keys or WASD | Move |
| Space | Attack |
| Shift | Dodge |
| Q | Switch weapon |
| E | Fireball |
| R | Heal |
| M | Mute or unmute music |
| P or Esc | Pause |

## Weapons
A swing lasts 300 ms plus the cooldown, and you cannot move during it.

| Weapon | Damage | Cooldown (ms) |
| --- | --- | --- |
| Sword | 15 | 100 |
| Lance | 30 | 400 |
| Axe | 20 | 300 |
| Rapier | 8 | 50 |
| Sai | 10 | 80 |

## Dodging
A dodge lasts 200 ms. You cannot be hurt during it, it interrupts your own swing, and you can dodge again after 700 ms.

Monsters glow red before they strike. Move out of reach, get behind something or dodge.

## Magic
You have 60 energy, which refills by 4 per second.

| Spell | Energy | Effect |
| --- | --- | --- |
| Fireball | 20 | 35 damage to what it hits; burns grass |
| Heal | 40 | Restores 20 health |

## Monsters
Monsters need a clear view to notice you, so scenery and grass are cover. "Leaf" is the chance of dropping a healing leaf worth 25 health.

| Monster | Health | Damage | Speed | Cooldown (ms) | Score | Leaf | Warning (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Squid | 100 | 20 | 3 | 1200 | 100 | 35% | 400 |
| Raccoon | 300 | 40 | 2 | 1800 | 500 | 100% | 600 |
| Spirit | 100 | 8 | 4 | 800 | 150 | 35% | 300 |
| Bamboo | 70 | 6 | 3 | 900 | 80 | 25% | 300 |

You have 100 health and 600 ms of invulnerability after each hit.

## Tuning
All of these numbers are in `code/settings.py`. They were checked with a scripted player (see DEVELOPMENT.md), not by people, so expect to adjust them.
