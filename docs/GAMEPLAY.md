# Playing and tuning the game

## Goal
Defeat all 35 monsters. Winning quickly earns a time bonus: 3000 points, minus 5 per second. The best score is saved in `savegame.json`.

## Controls
| Key | Action |
| --- | --- |
| Enter | Start, or play again after winning or dying |
| Arrow keys or WASD | Move |
| Space | Attack |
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

## Magic
You have 60 energy, which refills by 4 per second.

| Spell | Energy | Effect |
| --- | --- | --- |
| Fireball | 20 | 35 damage to what it hits; burns grass |
| Heal | 40 | Restores 20 health |

## Monsters
Monsters need a clear view to notice you, so scenery and grass are cover. "Leaf" is the chance of dropping a healing leaf worth 25 health.

| Monster | Health | Damage | Speed | Cooldown (ms) | Score | Leaf |
| --- | --- | --- | --- | --- | --- | --- |
| Squid | 100 | 20 | 3 | 1200 | 100 | 35% |
| Raccoon | 300 | 40 | 2 | 1800 | 500 | 100% |
| Spirit | 100 | 8 | 4 | 800 | 150 | 35% |
| Bamboo | 70 | 6 | 3 | 900 | 80 | 25% |

You have 100 health and 600 ms of invulnerability after each hit.

## Tuning
All of these numbers are in `code/settings.py`. They were chosen without playtesting, so expect to adjust them.
