# Playing and tuning the game

## Goal
Defeat all 35 monsters. If your health reaches zero the level restarts.

## Controls
| Key | Action |
| --- | --- |
| Enter | Start, or play again after winning |
| Arrow keys | Move |
| Space | Attack |
| Q | Switch weapon |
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

## Monsters
| Monster | Health | Damage | Speed | Cooldown (ms) | Score |
| --- | --- | --- | --- | --- | --- |
| Squid | 100 | 20 | 3 | 1200 | 100 |
| Raccoon | 300 | 40 | 2 | 1800 | 500 |
| Spirit | 100 | 8 | 4 | 800 | 150 |
| Bamboo | 70 | 6 | 3 | 900 | 80 |

You have 100 health and 600 ms of invulnerability after each hit.

## Tuning
All of these numbers are in `code/settings.py`. They were chosen without playtesting, so expect to adjust them.
