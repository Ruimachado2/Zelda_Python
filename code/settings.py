# game setup
WIDTH    = 1280	
HEIGTH   = 720
FPS      = 60
TILESIZE = 64
MUSIC_VOLUME = 0.2
SOUND_VOLUME = 0.3
SOUND_PITCHES = (0.92, 1.08) # a repeated sound is sometimes this much lower or higher
SOUND_NEAR = 250 # px from the player within which monsters are as loud as they can be
SOUND_FADE = 700 # px further, and they would be silent
SOUND_FAR = 0.15 # but they never get quieter than this

# weapons
ATTACK_TIME = 300 # ms, plus the weapon's cooldown
# the shorter the reach, the more damage per second
WEAPONS = {
    'sword'  : {'cooldown': 100, 'damage': 15, 'returns': 250},
    'lance'  : {'cooldown': 400, 'damage': 23, 'push': 1.6, 'pierces': 100},
    'axe'    : {'cooldown': 300, 'damage': 25, 'interrupts': True, 'stuns': 900},
    'rapier' : {'cooldown': 50,  'damage': 12, 'sneak': 3, 'again': 0.5},
    'sai'    : {'cooldown': 80,  'damage': 16, 'energy': 2, 'more_energy': 5},
}

# what each is best at: 'returns' ms from the start of a swing that send flames back (others RETURN_TIME),
# 'push' times the normal knockback, 'interrupts' attacks being prepared, 'sneak' damage on
# monsters that have not noticed the player (others SNEAK_DAMAGE), 'stuns' ms by a finishing blow, 'energy' for each swing that hits
# and with a finishing blow: 'pierces' px further, hits 'again' for this share of the damage, 'more_energy' on top
WEAPON_TRAITS = {'sword': 'Hits flames back, sends out waves', 'lance': 'Pushes further, third hits reach further', 'axe': 'Stops attacks, and third hits stun',
                 'rapier': 'Triple damage unnoticed, third hits twice', 'sai': 'Hits give energy, third hits even more'}

# every third hit in a row is a finishing blow
FINISHER_HITS = 3
FINISHER_TIME = 1500 # ms allowed from one hit to the next
FINISHER_DAMAGE = 1.5 # times normal
FINISHER_KNOCKBACK = 1.5
AGAIN_TIME = 150 # ms from a rapier's finishing blow to its second hit

WAVE_DAMAGE = 12 # of the wave that a sword's finishing blow sends out at full health
WAVE_RANGE = 260 # px
WAVE_SPEED = 11 # px per frame
WAVE_BODY = (24, 24) # px that scenery stops; less than its picture, so it flies along walls

# monsters (map ids come from map/map_Entities.csv)
PLAYER_ID = '394'
MONSTER_IDS = {'390': 'bamboo', '391': 'spirit', '392': 'raccoon', '393': 'squid'}
MONSTERS = {
    'squid'  : {'health': 100, 'damage': 20, 'speed': 3, 'attack_radius': 60,  'notice_radius': 360, 'knockback': 12, 'cooldown': 1200, 'size': 56, 'score': 100, 'drop': 0.35, 'windup': 400, 'angers': True, 'power_drop': 0.25},
    'raccoon': {'health': 300, 'damage': 40, 'speed': 2, 'attack_radius': 100, 'notice_radius': 400, 'knockback': 5, 'cooldown': 1800, 'size': 96, 'score': 500, 'drop': 1, 'windup': 600, 'charges': True},
    'spirit' : {'health': 100, 'damage': 10, 'speed': 4, 'attack_radius': 260, 'notice_radius': 350, 'knockback': 14, 'cooldown': 2400, 'size': 48, 'score': 150, 'drop': 0.35, 'windup': 500, 'throws': True, 'star_drop': 0.5, 'keeps_away': 140},
    'bamboo' : {'health': 70,  'damage': 6,  'speed': 3, 'attack_radius': 50,  'notice_radius': 300, 'knockback': 14, 'cooldown': 900, 'size': 48, 'score': 80, 'drop': 0.25, 'windup': 300, 'calls': 250, 'shield_drop': 0.12},
}

# how long a monster flashes after a hit (ms)
HIT_TIME = 300
WANDER_RANGE = 90 # px from where it stands; monsters that have not noticed the player stroll about
WANDER_PACE = 0.35 # times normal speed
WANDER_REST = (1500, 5000) # ms between strolls
WANDER_TIME = 1500 # ms at most
HUNTERS = 3 # when no more monsters than this are left, they come for the player, so nobody has to search for them
LOSE_INTEREST = 1.5 # monsters give up beyond this many times their notice radius
HURT_MEMORY = 4000 # ms after a hit in which a monster does not give up, however far away the player is
MONSTER_BODY = (56, 48) # movement hitbox
# how long the attack pose is held (ms)
ATTACK_POSE_TIME = 300
# monsters that charge run straight at where the player was, and are stunned if they hit scenery
CHARGE_DISTANCE = (180, 380) # px from the player when it starts
CHARGE_WINDUP = 700 # ms
CHARGE_TIME = 600 # ms
CHARGE_SPEED = 9 # px per frame
CHARGE_BLOCKED = 0.6 # of its speed; one that gets ahead more slowly than this has run into something
CHARGE_WIDTH = 30 # px around the hitbox that hurts
CHARGE_COOLDOWN = 5000 # ms from the start of one charge to the next
STUN_TIME = 1200 # ms
STUNNED_DAMAGE = 1.5 # times normal, for hits on a stunned monster
SNEAK_DAMAGE = 2 # times normal, for the first hit on a monster that has not noticed the player; not on a boss
# monsters that keep away back off when the player is nearer than that many px, unless ready to attack
SIDESTEP_PACE = 0.5 # times normal speed; monsters that throw walk around the player while they wait to throw again
SIDESTEP_ROOM = 40 # px that must be free on that side, or they turn round
# monsters that call alert others of their kind within that many px when they see the player
# and one of those that is badly hurt and alone runs to another, once, to fetch it
FLEE_HEALTH = 0.4 # of full health
FLEE_ALONE = 250 # px within which nobody else may be fighting
FLEE_RANGE = 600 # px at most to the other, with nothing in between
FLEE_PACE = 1.3 # times normal speed; the player is still faster
FLEE_TIME = 3000 # ms before it gives up and turns round
# monsters fight bravely beside a raccoon or a boss; when it falls, the smaller ones near it run away for a moment
SCARE_RANGE = 280 # px
SCARE_TIME = 2000 # ms
# monsters that anger move and attack faster when badly hurt
ANGRY_HEALTH = 0.4 # of full health
ANGRY_SPEED = 1.5 # times normal
# monsters that throw send a flame from their attack radius instead of striking
THROW_GAP = 1000 # ms between throws by different monsters, so a group takes turns; a boss does not wait
FLAME_SPEED = 6 # px per frame; the player walks at 5
FLAME_RANGE = 400 # px
FLAME_BODY = (18, 18) # hitbox
RETURN_TIME = 150 # ms from the start of a swing during which it sends flames back
RETURN_DAMAGE = 25
RETURN_SPEED = 10 # px per frame
STRIKE_REACH = 1.2 # a strike lands within this many times the attack radius

WALL_DAMAGE = 6 # for a monster knocked into scenery
WALL_SPEED = 6 # px per frame it must be flying at
WALL_GAP = 1000 # ms before the same monster can be hurt this way again

# player
PLAYER_HEALTH = 100
PLAYER_SPEED = 5 # px per frame
LEAF_HEALING = 0.25 # of full health; 'drop' above is the chance of a monster leaving a leaf
PICKUP_PULL = 110 # px; leaves and stars this near drift to the player when nothing of them would be wasted
PICKUP_SPEED = 7 # px per frame
DODGE_TIME = 200 # ms
DODGE_SPEED = 13 # px per frame; walking is PLAYER_SPEED
DODGE_COOLDOWN = 700 # ms from the start of one dodge to the next
PERFECT_DODGE_ENERGY = 10 # for dodging through an attack as it lands
RIPOSTE_TIME = 1500 # ms after such a dodge in which the next swing is a finishing blow
DASH_STRIKE_TIME = 250 # ms after a dodge ends in which a swing is a dash strike
DASH_STRIKE_DAMAGE = 1.5 # times normal
MOST_DAMAGE = 0.5 # share of full health that a single hit can take at most
INVULNERABLE_TIME = 600 # ms after being hit
TURN_TIME = 100 # ms from the start of a swing in which another direction still turns it, if it has not hit yet
PRESS_MEMORY = 250 # ms that a press waits for a swing or dodge to end
ATTACK_SOUNDS = {'squid': 'slash', 'raccoon': 'claw', 'spirit': 'fireball', 'bamboo': 'slash'}

# particle folders (graphics/particles)
ATTACK_EFFECTS = {'squid': 'slash', 'raccoon': 'claw', 'spirit': 'thunder', 'bamboo': 'leaf_attack'}
DEATH_EFFECTS = {'squid': 'smoke_orange', 'raccoon': 'raccoon', 'spirit': 'nova', 'bamboo': 'bamboo'}

# magic
PLAYER_ENERGY = 60
ENERGY_PER_SECOND = 4
GRASS_ENERGY = 5 # sometimes found in cut grass
GRASS_ENERGY_CHANCE = 0.25
GRASS_LEAF_CHANCE = 0.03 # of a healing leaf in cut grass, while the player is hurt
RUSTLING = 3 # pieces of grass per round that rustle, and hide a leaf or star
RUSTLING_APART = 500 # px at least from one to the next
RUSTLE_EVERY = 1800 # ms from one rustle to the next
RUSTLE_TIME = 700 # ms that it lasts
RUSTLE_SWAY = 5 # px to each side
HEAL_COST = 40
HEAL_AMOUNT = 0.2 # of full health
STAR_ENERGY = 0.5 # of full energy; 'star_drop' above is the chance when no leaf was left
SPRING_HEALING = 0.5 # of full health, from the one spring on the map; it also fills up energy, once per round
SPRING_HEALTH = 0.7 # share of full health at or below which it is used
SPRING_DISTANCE = 600 # px from the player's start at least
CHEST_SCORE = 500 # points in the hidden chest, times the difficulty factor; it also holds a star
CHEST_SPARKLE = 1300 # ms between the sparkles that give it away
POWER_TIME = 10000 # ms that a red star lasts; 'power_drop' is its chance when no leaf was left
POWER_DAMAGE = 1.5 # times normal
THUNDER_COST = 20
THUNDER_DAMAGE = 20 # to every monster in range
THUNDER_RANGE = 170 # px from the player
THUNDER_JUMP = 160 # px that it jumps on from a monster slowed by frost
FROST_COST = 20
FROST_RANGE = 200 # px from the player; flames of monsters this near go out too
FROST_TIME = 3000 # ms that monsters near the player are slow; half as long for a boss
FROST_PACE = 0.4 # of their normal pace, for walking, charging and recovering
FROST_TINT = (0, 40, 110) # added to its colours
FIREBALL_COST = 20
FIREBALL_DAMAGE = 35
FIREBALL_SPEED = 9 # px per frame
FIREBALL_RANGE = 450 # px
BURN_DAMAGE = 4 # each time, for a monster hit by a fireball; not in the rain
BURN_TIMES = 3
BURN_GAP = 700 # ms
MELT_DAMAGE = 1.5 # times normal, for a fireball on a monster slowed by frost; it thaws
GRASS_FIRE_STEPS = 3 # how many pieces of grass away a fireball's fire spreads; not in the rain
GRASS_FIRE_GAP = 350 # ms from one piece to the next

# each kill soon after the last one is worth more: 1x, 1.5x, 2x ...
COMBO_TIME = 5000 # ms
COMBO_STEP = 0.5
COMBO_LIMIT = 5 # kills in a row that count
COMBO_ENERGY = 4 # for each kill after the first in a row

# winning quickly is worth extra points
TIME_BONUS = 3000
TIME_BONUS_LOSS = 5 # points lost per second

# each round after the first adds this much to monsters' health and damage
ROUND_GROWTH = 0.25
ROUND_DAMAGE_GROWTH = 0.12 # slower, as the player gains little health
# by then upgrades add up, so each round after this one adds more on top of that
LATE_ROUND = 7
LATE_GROWTH = 0.1
LATE_DAMAGE_GROWTH = 0.12

# chosen on the title screen: monsters' health and damage, and what points are worth
DIFFICULTIES = {'Easy': (0.7, 0.5), 'Normal': (1, 1), 'Hard': (1.3, 1.5), 'Expert': (1.6, 2)}

# three of these are offered after each round (keys 1, 2 and 3); they add up until death
# name of the player's number: (text, what it adds, what it starts at)
UPGRADES = {
    'max_health': ('Health +30', 30, PLAYER_HEALTH),
    'max_energy': ('Energy +20', 20, PLAYER_ENERGY), # also refills faster, in proportion
    'strength'  : ('Damage +20%', 0.2, 1), # weapons and fireballs
    'speed'     : ('Speed +12%', 0.6, PLAYER_SPEED),
    'dodge_rate': ('Dodge more often', 0.4, 1), # divides the cooldown
    'luck'      : ('Double luck', 1, 1), # multiplies the chance of leaves and energy
    'mending'   : ('Healing +40%', 0.4, 1), # for leaves and the spell
    'thrift'    : ('Cheaper spells', 0.25, 1), # divides their cost
    'leech'     : ('2 health per kill', 2, 0),
    'spell_reach': ('Spells reach +20%', 0.2, 1),
    'combo_time': ('Combos last 1.5 s longer', 1500, 0),
    'thorns'    : ('Attackers take 15 damage', 15, 0),
    'pierce'    : ('Fireballs go through one more', 1, 0), # monster, before they stop at the next
    'dodge_hit' : ('Dodging hits for 10', 10, 0), # each monster on the way, once per dodge
}
UPGRADES_OFFERED = 3
UPGRADE_LIMIT = 5 # how often the same one can be chosen
SWAP_COST = 1000 # points for three other upgrades, once per round

UPGRADE_DELAY = FPS # frames after a win before an upgrade can be chosen

# every round after the first replaces one monster per line with a tougher one
PROMOTED_ROUNDS = 6 # after this many the mix stays the same, so no kind disappears and raccoons do not take over
PROMOTIONS = (('bamboo', 'spirit'), ('bamboo', 'squid'), ('squid', 'raccoon'))
RACCOON_DISTANCE = 600 # px; shuffled raccoons and spirits start at least this far from the player

# every few rounds one monster is a boss; these multiply its normal numbers
BOSS_EVERY = 3 # rounds
BOSSES = {'raccoon': (3, 1.5, 1.25), 'spirit': (8, 2.5, 1.25), 'bamboo': (10, 2.5, 3), 'squid': (8, 2.2, 1.5)} # they take turns; health, size and damage
BOSS_REACH = 1.5 # attack radius
BOSS_KNOCKBACK = 0.25 # hard to push, or quick weapons could keep one from ever attacking
BOSS_SCORE = 4
FURIOUS_HEALTH = 0.4 # share of full health below which a boss is furious
FURIOUS_PACE = 1.2 # how much faster it then moves and attacks; a spirit must stay slower than the player
BOSS_REST = 900 # ms that a boss catches its breath after a charge, flames, ink or calling helpers; less when furious
BOSS_CHARGE_COOLDOWN = 3000 # ms
INK_GAP = 4500 # ms between the times that a giant squid spits ink
INK_SPOTS = 3 # at a time, or two more when furious: one at the player, the others around
INK_RADIUS = 75 # px
INK_WARNING = 1000 # ms
INK_SPREAD = 150 # px
INK_DAMAGE = 0.6 # of its normal damage
INK_RANGE = 700 # px
BOSS_FLAMES = (-22, 0, 22) # degrees; a throwing boss throws one each way
FURIOUS_FLAMES = (-44, -22, 0, 22, 44)
RING_EVERY = 3 # each third time a giant spirit throws a ring of flames instead, and glows yellow before it
RING_FLAMES = 10 # all around, except where the player stands
RING_GAP = 36 # degrees to each side of the player that stay free, enough for standing next to it
RING_GLOW = (110, 90, 0) # added to its colours as a warning; other attacks glow red
FURIOUS_CHARGE_COOLDOWN = 2200 # ms
FURIOUS_HELPERS = 3 # at a time, and one more at once
HELPERS = 2 # small ones that a calling boss brings at a time; they give no points and leave nothing
HELPERS_LIMIT = 4 # alive at once
HELPERS_COOLDOWN = 8000 # ms

# from the second round on, one ordinary monster is golden: tougher, worth more, and it always leaves healing and energy
GOLDEN_MORE = 6 # one more after every so many rounds
GOLDEN_LIMIT = 3
GOLDEN_HEALTH = 2 # times normal
GOLDEN_SCORE = 5
GOLDEN_SPARKLE = 900 # ms between sparkles
GOLDEN_TINT = (90, 60, 0) # added to its colours

# a won round gets a grade; each of these costs one step
GRADES = 'SABC'
GRADE_HITS = 3 # every so many hits taken
GRADE_TIMES = (240, 360) # s; longer than each of these
# and missing the challenge

LEFTOVER_BONUS = 100 # points for each leaf or star still on the ground at the end of a won round
UNTOUCHED_BONUS = 2000 # points for a round won without being hit
BOUNTY_EVERY = 4 # rounds, from the second on: one marked monster is worth extra if it is defeated before all others
BOUNTY_SCORE = 1000 # points, times the difficulty factor
BOUNTY_COLOUR = 'white' # of the arrow to it and the ring around it on the map
SERIES_BONUS = 500 # points more for each challenge met just before, in the rounds in a row
SERIES_LIMIT = 4 # challenges in a row that count
CHALLENGE_BONUS = 1500 # points for meeting the extra goal of a round, from the second round on

# in later rounds some monsters have a special power: kind -> (name, first round, colours added, colours taken)
# one from that round on, and one more every three rounds, up to the limit
VARIANTS = {'spirit': ('icy', 4, (0, 30, 90), (70, 20, 0)),
            'bamboo': ('healing', 5, (70, 40, 70), (0, 0, 0)),
            'squid': ('fiery', 6, (40, 0, 0), (60, 70, 40)),
            'raccoon': ('stony', 7, (0, 20, 50), (90, 50, 0))}
VARIANTS_LIMIT = 4
HEALING_GAP = 3000 # ms between the times that a healing bamboo monster helps the others
HEALING_RANGE = 220 # px
HEALING_SHARE = 0.12 # of a monster's full health; a boss gets a quarter of that
HEALER_DISTANCE = 190 # px that it stays away from the player while others within its healing range fight
STONY_SHARE = 0.5 # of the damage that a stony raccoon takes while it is not stunned
BLAST_DELAY = 800 # ms from the death of a fiery squid to its explosion
BLAST_RADIUS = 95 # px
BLAST_DAMAGE = 15 # to the player
BLAST_MONSTER_DAMAGE = 45
CHILL_TIME = 2000 # ms that the flame of an icy spirit slows the player
CHILL_PACE = 0.55 # of their normal speed; a dodge is as fast as ever

# feedback when the player is hurt
SHAKE_FRAMES = 12
BLOW_SHAKE = 5 # frames, and px at first, when a finishing blow lands
BLOW_RING = (24, 78) # px; the radius of the ring that it sends out, at first and at last
HURT_SIDE_TIME = 700 # ms that a red arc shows where a hit came from
TRAIL_SPEED = 0.006 # share of a bar per frame; how fast the pale part after a hit goes away
LOW_HEALTH = 0.3 # the screen edge pulses red below this share of full health

# from the second round on, barrels stand around that explode a moment after something strikes them
BARRELS = 5
BARREL_FUSE = 1200 # ms
BARREL_RADIUS = 120 # px
BARREL_DAMAGE = 20 # to the player
BARREL_MONSTER_DAMAGE = 60 # grows with the health of monsters from round to round
BARREL_DISTANCE = 400 # px from the player's start at least, and from one to the next

# from the second round on, a shrine trades health for damage until the end of the round, when it is struck
SHRINE_COST = 0.25 # of full health; it takes nothing from a player who has no more than that
SHRINE_DAMAGE = 1.25 # times normal
SHRINE_PEACE = 350 # px; it does nothing while a monster this near has noticed the player, so nobody uses it by accident in a fight
SHRINE_NEAR = 140 # px at which the screen tells what it does
SHRINE_COLOUR = '#e4dcc9' # on the map
BARREL_COLOUR = '#d9763a' # on the large map

# every few rounds it is night: you see less, and so do the monsters
NIGHT_EVERY = 4 # rounds
EVENING_LIGHT = (255, 120, 40, 42) # over the round before a night: red, green, blue and strength
NIGHT_SIGHT = 0.75 # of a monster's normal notice radius
NIGHT_SLEEPERS = 3 # one in so many ordinary monsters is asleep at night
SLEEP_HEARING = 110 # px at which it wakes up
NIGHT_LIGHT = 330 # px of light around the player
FIRE_LIGHT = 150 # px of light around anything that burns
FIRE_LIGHTS = 12 # at most at once
NIGHT_DARKNESS = 215 # 0 to 255

# every few rounds there is fog: monsters notice you only from nearby, and you see less too
FOG_EVERY = 7 # rounds
FOG_SIGHT = 0.5 # of a monster's normal notice radius
FOG_LIGHT = 420 # px around the player that stay clear
FOG_THICKNESS = 190 # 0 to 255
SEEN_SHARE = 0.8 # of the light at night, or of the clear place in fog, in which something can still be made out

# rounds after the first with no weather, boss or bounty have falling stars
STARFALL_GAP = (7000, 11000) # ms from one to the next
STARFALL_DISTANCE = (180, 420) # px from the player
STARFALL_TIME = 1100 # ms from the sky to the ground
STARFALL_WAY = (260, 640) # px that it comes across and down
STARFALL_STAYS = 12000 # ms before it is gone; for the last quarter it fades

# every few rounds it rains
RAIN_EVERY = 5 # rounds
RAIN_FIRE = 0.7 # how far fireballs and flames fly, compared with normal
RAIN_THUNDER = 1.4 # and how far thunder reaches
STORM_GAP = (4000, 7000) # ms between strikes of lightning
STORM_SPREAD = 240 # px from the player at most
STORM_WARNING = 1100 # ms that a circle on the ground shows where
STORM_RADIUS = 80 # px
STORM_DAMAGE = 12 # to the player
STORM_MONSTER_DAMAGE = 40
RAIN_DROPS = 170 # on the screen
RAIN_FALL = (-0.25, 0.9) # px per ms

HINT_DISTANCE = 260 # px; a monster this near brings up hints about fighting

# the help page: one line about each monster
MONSTER_TIPS = {
    'bamboo' : ('Bamboo', 'Weak, but calls others nearby when it sees you'),
    'squid'  : ('Squid', 'Hits hard, and gets faster when badly hurt'),
    'spirit' : ('Spirit', 'Throws fire - swing just in time to hit it back'),
    'raccoon': ('Raccoon', 'Charges - lure it into a tree, then hit it hard'),
}

# the second help page, under the weapons
MOVE_TIPS = (
    'A third hit in a row is strong, and so is one after dodging an attack',
    'Monsters that are stunned or have not noticed you take more damage',
    'Swing just as a flame arrives to hit it back',
    'Thunder stops attacks being prepared - fire hurts slowed monsters more',
    'A purple star stops one hit',
)

# shown after dying, by what did it: the first whose words are in its name
DEATH_TIPS = {
    'lightning'    : 'Leave the yellow circles before they fill up',
    'barrel'       : 'Step back from a barrel at once when you have struck it',
    'giant raccoon': 'Stand near a tree, so that it runs into it and is stunned',
    'giant spirit' : 'Step between its flames, or swing to hit them back',
    'giant bamboo' : 'Defeat its helpers first, or they surround you',
    'giant squid'  : 'Keep moving when circles appear at your feet',
    'fiery squid'  : 'Step back from a fiery squid when it dies',
    'icy spirit'   : 'Dodge while you are slowed - that is as fast as ever',
    'squid'        : 'Dodge when it glows red, then strike back',
    'raccoon'      : 'Step aside when it glows red far away - it is about to charge',
    'spirit'       : 'Swing just as its flame arrives, or hide behind a tree',
    'bamboo'       : 'Surprise them one by one, before they call each other',
}

# the third help page: monsters with a special power, then the places
VARIANT_TIPS = {
    'spirit': ('Icy spirit', 'Its flames slow you down'),
    'bamboo': ('Healing bamboo', 'Heals the monsters around it - defeat it first'),
    'squid' : ('Fiery squid', 'Explodes a moment after its death'),
    'raccoon': ('Stony raccoon', 'Takes half damage - stun it first'),
}
# told at the start of the round in which something is there for the first time, as are the special powers above
FIRST_TIMES = {2: ('barrels and a shrine', ('New: barrels - they explode soon after a strike',
                                            'New: a shrine - gives damage for some health',
                                            'New: a golden monster - leaves healing and energy'))}
PLACE_TIPS = (
    'Yellow circles on the ground: step out before they fill up',
    'They hurt monsters too, so lure them in',
    'The blue pool heals you once per round when you are badly hurt',
    'Fire spreads through grass, but not in the rain',
)
# the fourth help page
BOSS_TIPS = {
    'raccoon': 'Charges often - stand near a tree, so it stuns itself',
    'spirit' : 'Step between its flames - stand still if it glows yellow',
    'bamboo' : 'Keeps bringing small ones - go for the big one when you can',
    'squid'  : 'Spits ink - leave the circles at your feet',
}
LATER_TIPS = (
    'A boss comes every third round, and is furious when badly hurt',
    'At night some monsters sleep - surprise them',
    'Each round hides a chest that sparkles',
    'Golden monsters are tough but leave healing and energy',
)
# the fifth help page
THING_TIPS = {
    'barrel': ('Barrel', 'Explodes soon after a strike - lure monsters to it'),
    'shrine': ('Shrine', 'Takes a quarter of your health for more damage this round'),
    'chest' : ('Hidden chest', 'Sparkles when you are near - walk up to open it'),
    'bounty': ('Bounty', 'The marked monster is worth more if you defeat it first'),
}
FIGHT_TIPS = (
    'A third hit in a row does something special with each weapon',
    'Frost puts out flames, and thunder jumps on from slowed monsters',
    'Each challenge met in a row is worth more than the last',
    'Bosses stand still for a moment after a big attack - strike then',
)
HELP_PAGES = 5

RUNS_KEPT = 5 # on the list of best runs

FADE_FRAMES = 24 # in which a new round comes out of the dark
SLOWER = 0.75 # speed of the whole game if the player wants it slower
LARGE_TEXT = 28 # px of hints and news if the player wants them larger; otherwise 20
HINT_WIDTH = 918 # px, between the weapon and the map; a longer hint takes two lines
NOTICE_TIME = 1200 # ms that a few words, such as a new volume, stay at the top
ANNOUNCE_FRAMES = 2 * FPS # how long the round number shows at the start
NEWS_FRAMES = 45 # longer for each line of news after the second

READY_FRAMES = 20 # in which the name of a move is gold once it works again
REFUSED_TIME = 300 # ms the energy bar flashes when a spell costs too much

OUTLINE = 3 # px around monsters, if the player wants it, with a dark edge of 1 px around that

# the small map in the corner
MAP_SCALE = 3 / TILESIZE # px on the map per px in the world
BIG_MAP = 3.4 # times as large, in the middle of the screen
MAP_WORDS = 24 # px from one line to the next of what the marks on the large map mean
# corners of the marks for what is not an ordinary monster, so that nobody has to tell them apart by colour alone
MAP_SHAPES = {'boss': ((-1, -1), (1, -1), (1, 1), (-1, 1)), 'golden': ((0, -1.4), (1.4, 0), (0, 1.4), (-1.4, 0)), 'special': ((0, -1.4), (1.3, 1), (-1.3, 1)),
              'barrel': ((-0.7, -1.2), (0.7, -1.2), (1.1, 0), (0.7, 1.2), (-0.7, 1.2), (-1.1, 0)),
              'item': ((-0.4, -1.3), (0.4, -1.3), (0.4, -0.4), (1.3, -0.4), (1.3, 0.4), (0.4, 0.4), (0.4, 1.3), (-0.4, 1.3), (-0.4, 0.4), (-1.3, 0.4), (-1.3, -0.4), (-0.4, -0.4))}
MAP_COLOURS = {'ground': '#46572b', 'wall': '#151c0c', 'monster': '#ff5c57', 'boss': '#ffb347', 'golden': '#ffe04a', 'special': '#ff9ae1', 'leaf': '#9dff7a', 'star': '#5fb4ff', 'power': '#ff9a3d', 'shield': '#c58bff', 'spring': '#6fe3e1', 'view': '#93a670', 'player': 'white'}
