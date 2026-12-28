# Development notes

## Setup
```
python -m venv .venv
.venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python code/main.py
```
Developed with Python 3.12 and pygame-ce 2.5.9 on Windows. The tests also pass on Linux, but the game has not been played there or on macOS.

## How the changes were tested
Changes were run headless (SDL's dummy video and audio drivers) with scripted key presses and behaviour checks.
The most useful checks are now an automated suite in `tests/`. It needs no window or sound and nothing beyond `requirements.txt`:
```
python -m unittest discover -s tests
```
`python tools/run_tests.py` runs the same tests in several processes: 17 seconds instead of 46 on one computer. Give it names of test classes to run only those.

The numbers of controller buttons on Linux follow its driver for Xbox controllers and have not been tried with a real one.

`tests/test_docs.py` fails when a number in the tables of GAMEPLAY.md is not that of the game. `tests/test_tidy.py` fails when an import, setting or function is not used.

It runs on a fake clock, so timing is the same on every machine. GitHub runs it on Windows and Linux for every pull request and every change to `main`.

`self.frames(n)` in a test plays `n` frames. All the drawing code runs, but only the last picture is really painted, because that takes most of the time. With `seen = False` not even that one is.

To look at a later round yourself, start it directly. It gives you random upgrades and saves nothing:
```
python code/main.py --round 9 --difficulty Hard
```

A simple scripted player is used to judge difficulty:
```
python tools/playtest.py --weapons sword lance --rounds 1 3 --upgrades hd
```
It ends with the number of games won in each round. Run it with `--help` for the options.

To see what a change does, play the same games with another commit or branch too. Its files go into a temporary folder, and the scripted player is the one you have now:
```
python tools/playtest.py --against main --weapons sword lance --rounds 3 9 --seeds 1 2 3 --upgrades hd
```
It shows the games won with both, and how many games went exactly the same way: all of them if the change does not touch the fights. The scripted player needs a version that has the healing pool; with `--simple` some older ones work too.

The scripted player walks out of yellow circles, and when it is badly hurt and cannot heal, it slows groups with frost and goes to the healing pool. The results below are from before it could; `--simple` switches these moves off, to compare with them. With sword and lance, seeds 1 to 3 and `--upgrades hdhdehdhdhd`, it won 6 of 6 games of round 12 and 1 of 6 of round 15 both with and without them.

Results as of PR 154, with sword, lance and axe:

| Round | Difficulty | Upgrades | Won |
| --- | --- | --- | --- |
| 1 | Normal | none | 9 of 9 |
| 1 | Hard | none | 5 of 6 |
| 3 (raccoon boss) | Normal | `hd` | 7 of 9 |
| 3 (raccoon boss) | Hard | `hd` | 3 of 6 |
| 5 (rain) | Normal | `hdhd` | 5 of 6 |
| 6 (spirit boss) | Normal | `hdhde` | 9 of 9 |
| 8 (night) | Normal | `hdhdehd` | 4 of 6 |
| 9 (bamboo boss) | Normal | `hdhdehdh` | 5 of 9 |
| 10 (rain) | Normal | `hdhdehdhd` | 5 of 9 |
| 12 (raccoon boss, night) | Normal | `hdhdehdhdhd` | 2 of 6 |

Rounds 1 to 6 were measured just before that PR, which does not change them. With this few games, a difference of one or two wins means little.

Hitting flames back (PR 158) made no clear difference to round 6: 8 of 9 won, against 9 of 9 just before. The scripted player only does it by accident.

Before and after PRs 156 to 165 together, with sword, lance and axe, seeds 1 to 3, normal, `--upgrades hd`:

| Round | Before | After |
| --- | --- | --- |
| 3 (raccoon boss) | 7 of 9 | 9 of 9 |
| 9 (bamboo boss) | 0 of 9 | 0 of 9 |

Before and after PRs 167 to 186 together, with sword, lance and axe, seeds 1 to 3, normal:

| Round | Upgrades | Before | After |
| --- | --- | --- | --- |
| 6 (spirit boss) | `hdhde` | 7 of 9 | 9 of 9 |
| 9 (bamboo boss) | `hdhdehdh` | 9 of 9 | 8 of 9 |
| 12 (raccoon boss, night) | `hdhdehdhdhd` | 4 of 9 | 8 of 9 |

With PRs 187 to 230, before and after the faster growth from round 8 on (PR 235), with the same weapons and seeds:

| Round | Upgrades | Before | After |
| --- | --- | --- | --- |
| 6 (spirit boss) | `hdhde` | 7 of 9 | the same numbers |
| 9 (bamboo boss) | `hdhdehdh` | 8 of 9 | 7 of 9 |
| 12 (raccoon boss, night) | `hdhdehdhdhd` | 9 of 9 | 7 of 9 |
| 15 (spirit boss, rain) | `hdhdehdhdhdsmo` | 9 of 9 | 5 of 9 |

Steeper growth (15% health and 20% damage more per round instead of 10% and 12%) left 1 of 9 in round 15. With PRs 237 to 284, before and after the limit on a single hit (PR 285), again the same weapons and seeds:

| Round | Upgrades | Before | After |
| --- | --- | --- | --- |
| 6 (spirit boss) | `hdhde` | 8 of 9 | not measured |
| 9 (bamboo boss) | `hdhdehdh` | 8 of 9 | 8 of 9 |
| 12 (squid boss, night) | `hdhdehdhdhd` | 8 of 9 | 8 of 9 |
| 15 (raccoon boss, rain) | `hdhdehdhdhdsmo` | 4 of 9 | 5 of 9 |
| 18 (spirit boss) | `hdhdehdhdhdsmohdk` | not measured | 4 of 9 |

The bosses of rounds 12 and later are not those of the tables above, since the giant squid joined them.

The scripted player does not use thunder or frost on fewer than three monsters, nor lure monsters into lightning.

Late rounds got easier. Furious bosses (PR 186) made no clear difference by themselves. The scripted player uses the new moves only by accident, so people may find it easier still.

### Earlier results
Results as of PR 131, with sword, lance and axe:

| Round | Difficulty | Upgrades | Won |
| --- | --- | --- | --- |
| 1 | Hard | none | 3 of 6 |
| 3 (raccoon boss) | Normal | `hd` | 8 of 9 |
| 3 (raccoon boss) | Hard | `hd` | 3 of 6 |
| 6 (spirit boss) | Normal | `hdhde` | 4 of 9 |
| 8 (night) | Normal | `hdhdehd` | 4 of 6 |
| 10 | Normal | `hdhdehdhd` | 0 of 6 |

Just before that PR, the first round on normal was won in all 9 games, and rounds 4 and 5 in 7 of 9 each. With this few games, a difference of one or two wins means little.

Rounds won out of 3 (seeds 1 to 3) with `--upgrades hd`, as of PR 70:

| Weapon | Round 2 | Round 3 (boss) |
| --- | --- | --- |
| Sword | 3 | 1 |
| Lance | 3 | 2 |
| Axe | 3 | 1 |
| Rapier | 3 | 2 |
| Sai | 3 | 2 |

The first round was won with every weapon.

Round 5 with four upgrades of one kind, sword, lance and axe, seeds 1 to 4 (12 games each):

| Upgrade | Won | Average killed |
| --- | --- | --- |
| None | 0 | 8.5 |
| Health | 6 | 23.6 |
| Energy | 3 | 20.2 |
| Damage | 1 | 20.7 |
| Speed | 0 | 13.9 |
| Dodge more often | 0 | 10.0 |
| Double luck | 1 | 13.2 |

The scripted player walks past leaves and dodges only at the last moment, so it undervalues the last three.

All results up to here were measured before PR 83, when a game could be affected by the one before it. They are real games, but running the same command again can give slightly different numbers.

As of PR 88, round 3 (the first boss) with `--upgrades hd`, sword, lance and axe, seeds 1 to 3 (9 games each):

| Difficulty | Won | Average killed |
| --- | --- | --- |
| Easy | 9 | 35.0 |
| Normal | 5 | 24.9 |
| Hard | 1 | 13.1 |

Games won out of 9 (sword, lance and axe, seeds 1 to 3) before and after PR 106. It includes PR 105, which made no clear difference by itself:

| Round | Upgrades | Before | After |
| --- | --- | --- | --- |
| 3 | `hd` | 5 | 6 |
| 5 | `hdhd` | 1 | 4 |

Round 6 with the giant spirit (`hdhde`, seeds 1 and 2) was won in 2 of 6 games.

The rest comes from older versions of the scripted player, which swung the axe and sai from too far away. On the first round, before PR 45:

| Weapon | Without dodging | With dodging |
| --- | --- | --- |
| Sword | Died, 31 of 35 killed | Won in 125 s |
| Lance | Won in 125 s | Won in 118 s |
| Axe | Died, 24 of 35 killed | Won in 139 s |
| Rapier | Won in 154 s | Won in 155 s |
| Sai | Won in 151 s | Won in 147 s |

These are single games by a player with perfect reactions, so they show that the game can be won, not how hard it feels.

Monsters killed out of 35 in round 5, without dodging, with four upgrades of one kind:

| Weapon | None | Health | Energy | Damage |
| --- | --- | --- | --- | --- |
| Sword | 11 | 30 | 35 (won) | 22 |
| Lance | 11 | 11 | 23 | 24 |
| Axe | 22 | 23 | 4 | 24 |

These are single games too, and small changes can swing them a lot.

Both tables are from before spirits threw fire and later rounds got tougher monsters. With those changes, dodging and with one upgrade per round, it won 4 of 5 games in rounds 2 and 3, and lost all 3 in round 5.

First round before and after PR 58, always dodging:

| Weapon | Before | After |
| --- | --- | --- |
| Sword (unchanged) | Won in 134 s | Won in 134 s |
| Lance | Won in 141 s | Won in 144 s |
| Axe | Won in 144 s | Died, 24 of 35 killed |
| Rapier | Won in 170 s | Won in 149 s |
| Sai | Died, 24 of 35 killed | Died, 30 of 35 killed |

It swings from the same distance with every weapon, which is too far for the axe and sai.

Before PR 66, with charging raccoons, it won 2 of 6 games in rounds 1 to 3. Almost all the damage came from spirits. With their longer pause it won 5 of the same 6.

Not covered: playing by hand and hearing the audio.

## Known limitations
- The path search reaches 16 tiles from the player, except for the last three monsters, and ignores other monsters.
- The raccoon's movement hitbox is much smaller than its artwork, so it overlaps trees.
- Controllers have only been tested with a simulated one.
- Switching to real fullscreen has not been tested; the tests use a simulated display.
