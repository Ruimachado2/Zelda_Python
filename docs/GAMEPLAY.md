# Playing and tuning the game

## Goal
Defeat all 35 monsters to win a round. Your score carries over, and each round adds 25% to the health of monsters and 12% to their damage. From round 8 on it is 35% and 24%. Dying starts a new game. When no monster is on screen, an arrow points to the nearest one, in the colour that it has on the map. The last three come for you by themselves, and so do the small ones that a giant bamboo monster brings; those do not count towards the three. Winning a round quickly earns a time bonus: 3000 points, minus 5 per second. Winning without being hit once adds 2000, and each leaf or star still on the ground 100. All of these are multiplied by the difficulty factor. From round 2 on, monsters are shuffled and three per round are swapped for tougher kinds, up to round 7.

Each kill within 5 seconds of the last is worth more: 1.5 times, then 2, 2.5 and at most 3 times the score. It also gives 4 energy. The line under the combo shrinks until it ends. The points for each kill float up from the monster.

In rounds 2, 6, 10 and so on there is a bounty: 1000 points, times the difficulty factor, if you defeat one marked monster before any other. It has a small target above it and a white ring around its dot on the map, and a white arrow points to it. Once another monster dies first, the bounty is gone.

From round 2 on, each round has a challenge worth 1500 points, times the difficulty factor. After meeting one, the next is worth 500 more, up to 3000 for the fourth in a row; missing one starts again at 1500. They take turns:

- Get hit at most 5 times
- Dodge through 3 attacks
- Cast no spells
- Defeat 3 monsters in quick succession
- Win within 5 minutes
- Land 10 finishing blows
- Hit 3 flames back
- Surprise 4 monsters that have not noticed you
- Defeat monsters with 3 different weapons in hand
- Land 5 swings right after a dodge
- Find the hidden chest
- Strike 3 monsters with one thunder
- Knock 5 monsters into scenery
- Never fall below 30% of your health
- Defeat 2 monsters with explosions or lightning
- Win without the healing pool

Its progress is on the right of the screen, green once reached and grey when missed.

A won round gets a grade: S, A, B or C. It drops one step for every 3 hits you take, one for needing more than 4 minutes and another for more than 6, and one for a missed challenge. The pause screen shows the grade so far; an unfinished challenge counts as missed until you meet it.

The end of a round shows the hits you took, the attacks you dodged, the most monsters you defeated in quick succession, and how many points came from monsters, from quick kills, from the chest and from a bounty. After dying it also names what defeated you, with a tip against it.

The five best finished games, in columns, and the number of monsters you have defeated are listed under S on the title screen, with your best score and your fastest win of any round on each difficulty, the rounds you have won, the furthest round, the bosses you have defeated, the time you have played and what defeats you most often. A game counts as finished when you die, and monsters are added when a round ends or you leave it.

Twenty-five long-term goals are listed under G on the title screen. Each is reached once and then kept. Those that need no win are told and saved during the round, and count even if you leave it.

The best score is saved in `savegame.json`, and so is the start of each round after the first. The title screen shows its round, difficulty and score. When you die in round 2 or later, the screen also sums up the whole game: rounds won, monsters defeated and time played. A round saved by an older version lacks these numbers, so the line is left out. Dying in round 2 or later clears the saved round, and winning round 1 in a new game replaces it. A won round is saved at once: if you close the game before choosing an upgrade, continuing brings you back to the same choice. A file that cannot be read is kept as `savegame.json.damaged`, and the game starts a new one. A saved round with impossible values is not offered. While another program holds the file, the game changes nothing in it.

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
| E | Fireball |
| F | Thunder |
| V | Frost |
| R | Heal. While paused: start this round again, with what you had at its start |
| Tab | Map: large, hidden, small |
| M | Turn all sound off or on |
| - and + | Volume |
| , and . | Volume of the music alone |
| H | Help, five pages (on the title and pause screens) |
| T | Title screen (while paused or after dying); a round in progress is lost, the saved start of it is kept |
| O | Options: shake and rumble, flashing, hints, music, damage numbers, the round clock, outlines around monsters, large hints and news, a slower game, and the volume (on the title and pause screens). Press the number of one, or mark it and use Enter, Left or Right |
| K on the options page | Choose other keys for attacking, dodging, the spells and the next weapon |
| P or Esc | Pause (also happens when you switch to another window) |
| Q while paused or on the title screen | Quit. While paused, like T, it asks first if you have defeated a monster in this round |
| F11 | Fullscreen, remembered for the next time |
| F12 | Save a picture of the screen in the folder `screenshots`, named after the date and time |

On the title and pause screens you can also move a cursor with the arrow keys or the stick, and press Enter or A. When you leave a round that you have begun, it starts at the line that goes back. Lines can be clicked too. After a round a click counts only once you have moved the mouse onto a line, so a late swing chooses nothing. With a controller connected the cursor starts at the second upgrade, and A always takes the marked one, while X takes the first and B the third.

You can choose other keys for seven of the moves (press O, then K). Keys that do something else while playing are refused, and two moves swap their keys if one takes the key of the other. The two Shift keys count as one. The texts on the screen follow, but this table lists the keys as they are at first. They are kept in `savegame.json`.

A controller works too, with the button layout listed in the [README](../README.md#controller). With both connected, the texts on the screen name the keys or buttons of whichever you used last.

An attack, dodge or spell pressed up to a quarter of a second too early, such as during a swing, happens as soon as it can. A button that is still down from choosing a line in a menu does nothing in the game until you let it go.

In the first round, hints at the bottom of the screen suggest moves you have not tried yet.

## Difficulty
Press D on the title screen to change it. It applies to new games; a saved round keeps its own.

| Difficulty | Monster health and damage | Points |
| --- | --- | --- |
| Easy | 70% | Half |
| Normal | 100% | Normal |
| Hard | 130% | One and a half times |
| Expert | 160% | Double |

Each has its own best score, listed under S on the title screen; the title screen itself shows the best of all four.

## Upgrades
After each round you choose one of three, picked at random from this list. You can choose from one second after the win, with 1, 2 or 3. Each line shows the number before and after: health, energy, the wait between dodges, the cost of a fireball, the monsters a fireball goes through, the damage of a dodge, or a share of what you started with. For an upgrade you have chosen before, it also tells how many of its five times are used. The screen tells if the next round has night, fog, rain, a boss, a bounty or falling stars, and what it brings for the first time. Press 4 to see three others instead, once per round, for 1000 points, or for free after a boss. Upgrades add up, each up to five times, and last until you die. The pause screen lists them.

| Upgrade | Effect |
| --- | --- |
| Health +30 | 30 more health |
| Energy +20 | 20 more energy, which also refills faster in proportion |
| Damage +20% | For weapons, all spells, burning and flames you hit back |
| Speed +12% | Faster walking |
| Dodge more often | Shorter wait between dodges: 500 ms with one, 389 ms with two |
| Healing +40% | Leaves, the heal spell and the spring restore more |
| Cheaper spells | With one, fireball, thunder and frost cost 16 and heal 32; with two, 13 and 27 |
| 2 health per kill | Also for monsters that burn or are struck by lightning |
| Spells reach +20% | Fireball, thunder and frost |
| Combos last 1.5 s longer | More time for the next quick kill |
| Attackers take 15 damage | When a strike or charge hurts you, not a flame |
| Fireballs go through one more | A fireball hits one more monster behind the first before it stops, then two, and so on. Scenery and grass still stop it |
| Dodging hits for 10 | Each monster you dodge through takes 10 damage, once per dodge |
| Double luck | Doubles the normal chance of leaves and stars, and of energy in cut grass; with two it is three times the normal chance |

## On screen
The news at the start of a round explain what you meet for the first time: barrels, the shrine and golden monsters in round 2, and each special power in its first round. The more lines, the longer they stay.

The news at the start of a round, and everything else that is told in the middle of the screen, stand on a dark band, so they can be read on any ground.

Under the health and energy bars, moves are white when they would work and grey when not, with their keys under them. While one recharges, its name turns white from left to right: for a dodge with time, for a spell with your energy. Once it works again it is gold for a third of a second. Heal stays grey while you are at full health. The screen edge pulses red below 30% health. A red arc around you shows where a hit came from. Damage to monsters floats up too, larger and yellow for finishing blows and for hits on stunned or unaware ones. Health you gain floats up in green, health you lose in red. The score turns gold once it is higher than your best on this difficulty.

At the bottom left is your weapon, and beside it the one you used before. Both stay the same in the next round.

The option "Outlines around monsters" draws a white line around each, for those who find them hard to see on the grass. A monster that was just hit still turns pale inside its line. It is off at first.

So is "Large hints and news", which makes the hints at the bottom, the news in the middle and the short messages at the top larger. What does not fit on one line takes two.

"Slower game" lets everything run at 75% of its speed, for more time to react: you, monsters, spells and waits alike. It is off at first, and you can switch it during a round. Times, such as your fastest win, count the slower seconds of the game, so scores and records stay comparable.

With the option "Flashing" off, nothing blinks quickly: whoever was hit is pale for a moment, a lit barrel glows, and the red edge at low health stays as it is.

The map in the corner shows you in white. Everything on it has its own shape as well as its own colour:

| Mark on the map | Meaning |
| --- | --- |
| Red dot | Ordinary monster |
| Pink triangle | Monster with a special power |
| Yellow diamond | Golden monster |
| Orange square | Boss |
| Green cross | Healing leaf |
| Blue, orange or purple cross | Star |
| Large light blue dot | Spring that is still full |
| Pale dot | Shrine that has not been used |
| White ring | Around the monster with the bounty |
| Orange-brown hexagon | Barrel, on the large map only |
| Thin frame | What you see on the screen |

Press Tab for the large map. Beside it stands what the marks on it mean; those that are not on the map now are left out.

## Sound
Monsters that are further away sound quieter. Swings, hits and spells are never played twice in a row at the same pitch, so a long fight sounds less monotonous.

## Weapons
A swing lasts 300 ms plus the cooldown, and you cannot move during it. Pressing another direction in the first 100 ms still turns it, unless it has hit something. A weapon chosen during a swing or dodge is taken up right after it. The shorter the reach, the more damage per second.

| Weapon | Damage | Cooldown (ms) | Best at |
| --- | --- | --- | --- |
| Sword | 15 | 100 | Hitting flames back: 250 ms instead of 150. At full health its finishing blow sends out a wave that does 12 damage up to 260 px away, also along walls |
| Lance | 23 | 400 | Pushing monsters 1.6 times as far; its finishing blow hits everything up to 100 px further ahead |
| Axe | 25 | 300 | Stopping attacks that are being prepared, except a boss's; its finishing blow stuns others for 0.9 seconds |
| Rapier | 12 | 50 | Triple damage instead of double on monsters that have not noticed you; its finishing blow hits a second time for half as much |
| Sai | 16 | 80 | 2 energy for each swing that hits, and 5 more for a finishing blow |

Every third swing in a row that hits is a finishing blow: the weapon glows, and it does one and a half times the damage and pushes further. At most 1.5 seconds may pass between hits, and a quick miss does not matter. Dots above your weapon at the bottom left count the hits, and turn gold when the next swing is a finishing blow. When it lands, a pale ring spreads from the monster and the picture shakes a little; the options "Flashing" and "Shake and rumble" switch these off.

A sword's wave that hits counts as its finishing blow landing, also when the blade itself touches nothing.

A swing that begins within a quarter of a second after a dodge is a dash strike: it glows too, and does one and a half times the damage.

A monster knocked hard into scenery takes 6 more damage, at most once per second. The lance is good at this.

## Dodging
A dodge lasts 200 ms. You cannot be hurt during it, it interrupts your own swing, and you can dodge again after 700 ms.

Monsters glow red before they strike, with a white mark above them. Move out of reach, get behind something or dodge.

Spirits throw a flame from a distance at where you are standing. Step aside, dodge through it, or let scenery or grass stop it. A swing that begins within 150 ms before the flame reaches your weapon sends it back, for 25 damage. It costs no energy and does not count as a spell.

Raccoons charge straight at you from a distance after glowing red for 700 ms. Step aside, or stand so that they run into scenery, also at an angle, which stuns them for 1.2 seconds. Only a wall that they barely graze does not stop them. Stars circle above a stunned monster, and hits on it do one and a half times the damage. A charge also hurts other monsters in the way, and you get the points if one dies. Frost slows a charge too, even one that is under way, so that it ends early. They rest 5 seconds between charges.

The giant raccoon has three times the health, more damage and reach, and only 3 seconds between charges.

Dodging through a strike, charge, flame, lightning or explosion as it lands gives 10 energy, once per dodge, and makes your next swing within 1.5 seconds a finishing blow.

## Magic
You start with 60 energy, which refills by 4 per second. One in four pieces of cut grass gives back 5, and while you are hurt three in a hundred hide a healing leaf. The energy bar flashes if a spell costs more than you have.

| Spell | Energy | Effect |
| --- | --- | --- |
| Fireball | 20 | 35 damage to what it hits, then 4 more three times while it burns, except in the rain; burns grass. Flies the way you walk, also diagonally |
| Thunder | 20 | 20 damage to every monster within 170 px, pushes them away and stops the attacks they are preparing, except a boss's |
| Frost | 20 | Monsters within 200 px walk, charge and recover at 40% of their pace for 3 seconds, a boss for one and a half. Puts out the flames flying within that distance |
| Heal | 40 | Restores 20% of full health |

A fireball does one and a half times the damage to a monster slowed by frost, which then thaws.

Thunder jumps from a monster slowed by frost to any others within 160 px of it, however far they are from you. If those are slowed too, it jumps on. A line of lightning shows it.

A fireball that burns grass sets fire to the grass next to it, up to three pieces away. Monsters touching burning grass catch fire. Burned grass gives nothing, and it does not burn in the rain.

## Monsters
Until they notice you, monsters stroll around their place. They need a clear view to notice you, so scenery and grass are cover. A question mark shows that one has lost you. One that is hit from far away comes for you for at least 4 seconds, even in fog. A hit on a monster that has not noticed you does double damage, except on a boss. Fire that keeps burning does not count as such a hit. "Leaf" is the chance of dropping a healing leaf that restores 25% of full health.

| Monster | Health | Damage | Speed | Cooldown (ms) | Score | Leaf | Warning (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Squid | 100 | 20 | 3 | 1200 | 100 | 35% | 400 |
| Raccoon | 300 | 40 | 2 | 1800 | 500 | 100% | 600 |
| Spirit | 100 | 10 | 4 | 2400 | 150 | 35% | 500 |
| Bamboo | 70 | 6 | 3 | 900 | 80 | 25% | 300 |

Squids below 40% health move and recover one and a half times as fast. Bamboo monsters that see you call any others within 250 px, marked with an exclamation mark. One that is below 40% health with no other monster fighting beside it cries "Help!" and runs to another bamboo monster in sight to fetch it, up to 600 px away and only once. You are faster, so finish it before it gets there. While waiting to throw again, spirits back away when you are near and otherwise walk slowly around you, so aim a fireball where they are going. They get out of corners by themselves, but you are faster. They always stand still before throwing.

Spirits near each other take turns throwing.

Smaller monsters fight bravely beside a raccoon or a boss. When it falls, those within 280 px that are after you cry "Run!", break off their attacks and run away from you for 2 seconds. You are faster, so defeat the big one first.

From round 2 on, one monster is golden, two from round 7 and three from round 13: twice the health and five times the score. It sparkles, always leaves a healing leaf and a blue star, and is a yellow diamond on the map.

In later rounds some monsters have their own colour and a special power. There is one of each at first, one more every three rounds, and at most four:

- Icy spirits, from round 4: their blue flames slow you to 55% of your speed for 2 seconds, counted down at the top left. Dodging still works as usual.
- Healing bamboo monsters, from round 5: every 3 seconds they give monsters within 220 px 12% of their health back, a boss 3%. While another monster fights near them they stay about 190 px away from you and do not attack; alone they do. You are faster, so run them down first.
- Fiery squids, from round 6: 0.8 seconds after their death they explode, for 15 damage to you and 45 to monsters. A yellow circle shows how far it reaches.
- Stony raccoons, from round 7: they take half damage, shown in grey, unless they are stunned. Lure them into scenery, or use the axe.

Every fourth round is at night, after an evening with orange light: you see clearly only around you, and monsters notice you from three quarters of the normal distance. Anything that burns gives light too. One in three ordinary monsters is asleep: it wakes up when you come within 110 px or hit it, and that first hit does double damage.

Monsters hidden by darkness or fog count as not on the screen: when you can see none, the arrow points to the nearest, however close it is. So does the arrow to the spring.

Every seventh round there is fog: monsters notice you only from half the normal distance, which is good for sneaking up on them.

Every fifth round it rains: fireballs and flames fly 30% less far, and thunder reaches 40% further. Every 4 to 7 seconds lightning strikes near you. A yellow circle shows where 1.1 seconds before, and fills with orange until then. It does 12 damage to you and 40 to monsters, so it pays to lure them in.

Rounds from the second on that have no night, fog, rain, boss or bounty, such as 11, 13 and 17, have falling stars instead: every 7 to 11 seconds a blue, orange or purple star comes down with a bright tail 180 to 420 px from you. It fades after 12 seconds, so be quick.

Every third round has a boss, which heals you fully when defeated. Its flames and ink vanish with it. A giant raccoon, spirit, bamboo monster and squid take turns. A line on the screen tells when it has seen you. After a charge, throwing flames, spitting ink or calling helpers a boss stands still for 0.9 seconds, with a puff of breath above it: your moment to strike. Below 40% health, marked on its bar, a boss is furious: it moves and attacks 1.2 times as fast, and its bar turns red. The spirit throws three flames at once. Every third time it glows yellow instead of red, and ten flames fly out in a ring with a gap where you stand: stay there, and do not walk sideways. The bamboo monster brings two small ones every 8 seconds, up to four at once, which give no points and leave nothing. The squid spits ink every 4.5 seconds: yellow circles appear at your feet and on two sides, and after a second they do 60% of its normal damage. When furious, the raccoon charges again after 1.8 seconds, the spirit throws five flames and the bamboo monster brings three helpers, up to five at once. The squid makes five circles, every 3.75 seconds.

When a spirit leaves no leaf, half of the time it leaves a blue star that restores 50% of full energy. When a squid leaves no leaf, one time in four it leaves an orange star that adds 50% damage for 10 seconds. When a bamboo monster leaves no leaf, about one time in eight it leaves a purple star: a shield that stops the next hit. Double luck applies to stars too.

Leaves and stars within 110 px drift to you when nothing of them would be wasted. Otherwise they wait until you walk over them.

Each round has one spring, a light blue dot on the map. Step into it with 70% health or less to get back half of your full health and all your energy. It works once per round. Below 30% health a light blue arrow points to it.

In each round three pieces of grass, far from each other, rustle now and then. Cut one to find a healing leaf, a blue star or an orange star; each is there once. In the first round one of them is near the start. Burned, they leave nothing.

Each round also hides a chest. It is not on the map, but it sparkles. Touch it for 500 points, times the difficulty factor, and a blue, orange or purple star.

From round 2 on, five barrels with a yellow sign stand in the open, in other places each round. A swing, spell, flame, charging monster or another explosion lights one, and 1.2 seconds later it explodes within 120 px: 20 damage to you and 60 to monsters, which grows from round to round as fast as their health. A yellow circle shows how far it reaches. A raccoon whose charge you stop before it runs lights nothing.

From round 2 on there is a shrine too, a stone with a red gem and a pale dot on the map. Strike it to give up a quarter of your full health and do 25% more damage, with weapons and spells, until the end of the round. A red gem above you shows that it works. It does so once per round, not while a monster within 350 px is after you, and never when it would kill you.

You start with 100 health and have 600 ms of invulnerability after each hit. A single hit never takes more than half of your full health.

## Tuning
All of these numbers are in `code/settings.py`. They were checked with a scripted player (see DEVELOPMENT.md), not by people, so expect to adjust them.
