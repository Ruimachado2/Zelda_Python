# How the code fits together

## Modules (`code/`)

| File | Responsibility |
| --- | --- |
| `main.py` | Window, music, game states (`title`, `playing`, `paused`, `help`, `scores`, `options`, `keys`, `goals`), main loop. |
| `level.py` | Builds the map and runs one frame of the world: what lies on the ground, the last monsters, bosses, news and drawing. |
| `combat.py` | `Combat`, the part of `Level` in which weapons and spells meet monsters. |
| `ending.py` | `Ending`, the part of `Level` after the last hit: bonuses, grade, upgrades and saving. |
| `camera.py` | `YSortCameraGroup` draws the ground and the sprites around the player, sorted by height on screen. |
| `rounds.py` | What each round brings: weather, boss and which monsters stand where. |
| `loot.py` | What defeated monsters leave. |
| `entity.py` | Shared movement, collision, shoving and animation. |
| `player.py` | Input, facing, attacks, dodging, weapon switching, spells, health, energy and upgrades. |
| `enemy.py` | Monster states, sight, attacks, damage, knockback. |
| `weapon.py` | The weapon sprite shown during a swing, and the area it hits. |
| `tile.py` | Scenery and invisible walls. |
| `spring.py` | The healing pool. |
| `chest.py` | The hidden chest. |
| `barrel.py` | The barrels that explode. |
| `shrine.py` | The stone that trades health for damage. |
| `obstacles.py` | Fast lookup of nearby obstacle hitboxes. |
| `navigation.py` | Path search from the player, shared by all monsters. |
| `particles.py` | One-off effect animations and damage numbers. |
| `hazards.py` | Marked places on the ground that are about to hurt everyone in them. |
| `magic.py` | The fireball, the flames spirits throw and those hit back. |
| `pickup.py` | Healing leaves, energy, power and shield stars. |
| `highscore.py` | Loads and saves the best score and runs, fastest wins, totals, the current round, difficulty, volume and chosen keys. |
| `ui.py` | Health and energy bars, monster bars, weapon icon, score, banners, arrow to hidden monsters. |
| `challenge.py` | The extra goal of each round. |
| `goals.py` | Long-term goals. |
| `gameclock.py` | Game time that stops while paused and runs slower in a slower game. |
| `minimap.py` | The small map in the corner. |
| `controls.py` | Turns controller input into keyboard keys, and knows the keys that the player chose. The rest of the game asks for the normal key of a move. |
| `options.py` | What the player has switched off. |
| `sound.py` | Loads sounds, with a lower and a higher copy of each; volume and mute. |
| `support.py` | CSV map and image loading. Images are shared, so copy one before drawing on it. |
| `settings.py` | Every tunable number. |

`tools/run_tests.py` runs the tests in several processes. `tools/playtest.py` plays the game with a scripted player, to judge difficulty or to compare two versions.

## One frame while playing

1. `Game.run` reads events and calls `Game.frame`.
2. `Level.run` draws the map, sprites and interface.
3. If the player is dead it shows the death banner and stops there.
4. The navigator searches again if needed. If no monsters remain it shows the victory banner and stops there.
5. Each monster decides what to do (`think`), which includes attacking.
6. All visible sprites update (movement, animation, effects).
7. Overlapping monsters are pushed apart.
8. The weapon damages monsters and cuts grass, then fireballs do the same. Monster flames hit the player.
9. Lightning, ink and explosions that are due hurt everyone in their circles.
10. The player picks up leaves and stars that are of use, and visits the spring and the chest.

## Sprite groups

| Group | Contents |
| --- | --- |
| `visible_sprites` | Everything drawn. |
| `obstacle_sprites` | Walls, objects and grass (`ObstacleGroup`). |
| `enemy_sprites` | Living monsters. |
| `grass_sprites` | Grass that can still be cut. |
| `pickup_sprites` | Leaves and stars on the ground. |
| `player.spell_sprites` | Fireballs, waves of the sword and returned flames in flight. |
| `flame_sprites` | Flames thrown by monsters. |
| `barrel_sprites` | Barrels that have not exploded; they are obstacles too. |
| `number_sprites` | Damage numbers, drawn on top. |

## Map files (`map/`)

| File | Used for |
| --- | --- |
| `map_FloorBlocks.csv` | Invisible walls. |
| `map_Grass.csv` | Grass tiles (the image is picked at random). |
| `map_Objects.csv` | Scenery; each number is an image in `graphics/objects`. |
| `map_Entities.csv` | `394` player, `390` bamboo, `391` spirit, `392` raccoon, `393` squid. |
| `map_Floor.csv`, `map_Details.csv` | Not read. The floor is the single image `graphics/tilemap/ground.png`. |

Tiles are 64 px. `-1` means empty.
