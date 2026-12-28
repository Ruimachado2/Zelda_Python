"""Plays whole rounds with a simple scripted player, to judge difficulty without playing by hand.

    python tools/playtest.py                                  every weapon, first round
    python tools/playtest.py --weapons sword axe --rounds 3 --upgrades hd
    python tools/playtest.py --seeds 1 2 3 --no-dodge
    python tools/playtest.py --simple                         without frost, the healing pool or leaving circles
    python tools/playtest.py --against main --rounds 3 9       the same games with another version of the game

It reacts instantly and never plans ahead, so compare its results with each other,
not with what a person would do. The same options always give the same result.
"""
import argparse, io, itertools, multiprocessing, os, random, shutil, subprocess, sys, tarfile, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tests'))
import helpers
from helpers import *
from level import Level
from navigation import Navigator
from obstacles import ObstacleGroup

UPGRADE_LETTERS = {'h': 'max_health', 'e': 'max_energy', 'd': 'strength', 's': 'speed', 'o': 'dodge_rate', 'l': 'luck', 'c': 'thrift', 'm': 'mending', 'k': 'leech', 'r': 'spell_reach', 't': 'thorns', 'b': 'combo_time',
                   'p': 'pierce', 'a': 'dodge_hit'}

def key_towards(way):
    """The arrow key closest to a direction."""
    if abs(way.x) >= abs(way.y):
        return pygame.K_RIGHT if way.x > 0 else pygame.K_LEFT
    return pygame.K_DOWN if way.y > 0 else pygame.K_UP

class Bot(GameTest):
    def start(self, weapon, round_number, upgrades, seed, dodges, difficulty = 'Normal', simple = False):
        self.setUp()
        random.seed(seed)
        gear = {name: start for name, (_, _, start) in UPGRADES.items()}
        for letter in upgrades:
            name = UPGRADE_LETTERS[letter]
            gear[name] += UPGRADES[name][1]
        self.game.level = Level.resume({'round': round_number, 'score': 0, 'weapon': weapon, 'difficulty': difficulty, 'upgrades': gear})
        self.level.draw = lambda: None # nobody is watching, and it is much faster
        self.dodges = dodges
        self.simple = simple # play as before it knew frost, the healing pool and circles
        self.monsters = self.level.enemy_sprites.sprites() # without those a boss brings later
        self.frame = 0
        self.stuck = 0
        self.last_place = None
        self.camp = None # while walking: the last place it got away from, and when
        self.target = None

        # grass can be cut, so plan through it
        solid = ObstacleGroup()
        solid.add([o for o in self.level.obstacle_sprites if o not in self.level.grass_sprites])
        self.navigator = Navigator(solid, 200)

        self.player.facing = 'right'
        self.player.start_attack()
        self.reach = self.player.weapon.swing.rect.right - self.player.rect.centerx
        self.player.end_attack()

    def threat_keys(self, me):
        """Dodge whatever is about to land."""
        for flame in self.level.flame_sprites:
            if me.distance_to(flame.pos) < 75:
                return [pygame.K_LSHIFT, pygame.K_UP if abs(flame.direction.x) > abs(flame.direction.y) else pygame.K_RIGHT]
        for enemy in self.level.enemy_sprites:
            distance = me.distance_to(enemy.pos)
            if enemy.charge_way and distance < 200:
                sideways = pygame.K_UP if abs(enemy.charge_way.x) > abs(enemy.charge_way.y) else pygame.K_RIGHT
                return [sideways, pygame.K_LSHIFT] if distance < 130 else [sideways]
            left = enemy.last_attack + enemy.stats['windup'] - gameclock.now()
            if enemy.winding_up and not enemy.stats.get('throws') and left < 150 and distance < enemy.stats['attack_radius'] * 1.3:
                return [pygame.K_LSHIFT, key_towards(me - enemy.pos)]
        return None

    def circle_keys(self, me):
        """Walk out of a circle that is about to hurt, and dodge if there is little time."""
        # half a second is enough to walk out, so fight on until then
        inside = [hazard for hazard in self.level.hazards if me.distance_to(hazard.pos) <= hazard.radius + 20 and (1 - hazard.share()) * hazard.delay < 500]
        if not inside:
            return None
        hazard = max(inside, key = lambda one: one.share())
        ways = {pygame.K_RIGHT: (40, 0), pygame.K_LEFT: (-40, 0), pygame.K_DOWN: (0, 40), pygame.K_UP: (0, -40)}
        free = [key for key, way in ways.items() if not self.level.obstacle_sprites.touching(self.player.hitbox.move(way))]
        if not free:
            return None
        key = max(free, key = lambda key: hazard.pos.distance_to(me + ways[key]))
        left = (1 - hazard.share()) * hazard.delay
        return [key, pygame.K_LSHIFT] if left < 200 else [key]

    def in_trouble(self):
        """Badly hurt, and without the energy to heal."""
        return not self.simple and self.player.health <= self.player.max_health / 2 and self.player.energy < self.player.cost(HEAL_COST)

    def frost_keys(self, me):
        near = [e for e in self.level.enemy_sprites if me.distance_to(e.pos) < FROST_RANGE - 20 and not e.chilled()]
        if len(near) >= 3 and self.player.energy >= self.player.cost(FROST_COST):
            return [pygame.K_v] if self.frame % 2 else []
        return None

    def fight_keys(self, me, gap):
        player = self.player
        side = min(abs(gap.x), abs(gap.y))
        close = self.reach + (75 if self.target.name == 'raccoon' else 20)
        if player.health <= player.max_health / 2 and player.energy >= player.cost(HEAL_COST):
            return [pygame.K_r] if self.frame % 2 else []
        crowd = [e for e in self.level.enemy_sprites if me.distance_to(e.pos) < THUNDER_RANGE - 20]
        if len(crowd) >= 3 and player.energy >= player.cost(THUNDER_COST) and player.health > player.max_health / 2:
            return [pygame.K_f] if self.frame % 2 else []
        if gap.length() < close and side < 45:
            return [key_towards(gap), pygame.K_SPACE]
        if (gap.length() < 400 and side < 20 and self.target.alert and self.frame % 2
                and player.health > player.max_health / 2 and player.energy >= player.cost(FIREBALL_COST)):
            return [key_towards(gap), pygame.K_e]
        return None

    def walk_keys(self, me, place):
        self.navigator.update(place)
        way = pygame.math.Vector2(self.navigator.next_point(self.player.hitbox, place)) - me
        self.stuck = self.stuck + 1 if self.last_place == me and not self.player.attacking else 0
        if self.camp is None or me.distance_to(self.camp[0]) > 60:
            self.camp = me, self.frame
        if self.frame - self.camp[1] > FPS * 5 and self.frame % 60 < 30:
            # stepping back and forth on one spot: walk one way for a moment
            return [(pygame.K_UP, pygame.K_LEFT, pygame.K_DOWN, pygame.K_RIGHT)[self.frame // 60 % 4]]
        if self.stuck > 40:
            return [random.choice([pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT]), pygame.K_SPACE]
        if self.stuck > 1:
            return [key_towards(way), pygame.K_SPACE] # probably grass
        keys = []
        if abs(way.x) > 4:
            keys.append(pygame.K_RIGHT if way.x > 0 else pygame.K_LEFT)
        if abs(way.y) > 4:
            keys.append(pygame.K_DOWN if way.y > 0 else pygame.K_UP)
        return keys

    def step(self):
        me = pygame.math.Vector2(self.player.hitbox.center)
        if self.frame % 15 == 0 or not self.target.alive():
            self.target = min(self.level.enemy_sprites, key = lambda enemy: me.distance_to(enemy.pos))
        gap = self.target.pos - me
        keys = self.threat_keys(me) if self.dodges else None
        if keys is None and not self.simple:
            keys = self.circle_keys(me)
        trouble = self.in_trouble()
        if keys is None and trouble:
            keys = self.frost_keys(me)
        # turning its back on a monster nearby would only get it hurt
        pool = trouble and self.level.spring.full and not any(e.alert and me.distance_to(e.pos) < 200 for e in self.level.enemy_sprites)
        if keys is None and not pool:
            keys = self.fight_keys(me, gap)
        if keys is None:
            keys = self.walk_keys(me, self.level.spring.rect.center if pool else self.target.hitbox.center)
        else:
            self.camp = None
        self.last_place = me
        self.hold(*keys)
        self.frames()
        self.frame += 1

def play(options):
    weapon, round_number, upgrades, seed, dodges, seconds, difficulty, simple = options
    helpers._ticks = 0 # how times round depends on when a game starts
    gameclock.reset() # or pauses before this would make the time negative
    bot = Bot()
    try:
        bot.start(weapon, round_number, upgrades, seed, dodges, difficulty, simple)
        while not bot.level.finished() and bot.frame < seconds * FPS:
            bot.step()
        end = 'won' if bot.level.won() else 'died' if bot.level.lost() else 'ran out of time'
        return (f'{weapon:7} round {round_number}  seed {seed}  {difficulty}  {end} after {bot.frame // FPS} s, '
                f'{sum(not enemy.alive() for enemy in bot.monsters)} of {len(bot.monsters)} killed, '
                f'health {bot.player.health} of {bot.player.max_health}')
    finally:
        bot.doCleanups()

def summary(lines):
    """How many games were won in each round, from the lines about each game."""
    rounds = {}
    for line in lines:
        number = int(line.split(' round ')[1].split()[0])
        rounds.setdefault(number, []).append(' won after ' in line)
    return [f'round {number}: {sum(won)} of {len(won)} won' for number, won in sorted(rounds.items())]

def fetch(commit, folder):
    """Put the game of another commit into this folder, with the scripted player of this one. The project itself stays as it is."""
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    packed = subprocess.run(['git', 'archive', '--format=tar', commit, 'code', 'audio', 'graphics', 'map'], cwd = root, capture_output = True)
    if packed.returncode:
        sys.exit(packed.stderr.decode(errors = 'replace').strip())
    with tarfile.open(fileobj = io.BytesIO(packed.stdout)) as files:
        files.extractall(folder, filter = 'data')
    for path in ('tools/playtest.py', 'tests/helpers.py'):
        os.makedirs(os.path.join(folder, os.path.dirname(path)))
        shutil.copy(os.path.join(root, path), os.path.join(folder, path))

def play_other(commit, words):
    """The lines about the same games with another version."""
    with tempfile.TemporaryDirectory() as folder:
        fetch(commit, folder)
        result = subprocess.run([sys.executable, os.path.join(folder, 'tools', 'playtest.py'), *words], stdout = subprocess.PIPE, text = True)
    if result.returncode:
        sys.exit(f'The game of {commit} could not be played')
    return [line for line in result.stdout.splitlines() if ' seed ' in line]

def compare(before, after):
    """The games won in each round with both versions, and how many games went exactly the same way."""
    same = sum(one == other for one, other in zip(before, after))
    return [f'{old} before, {new.split(": ")[1]} now' for old, new in zip(summary(before), summary(after))] + [f'{same} of {len(after)} games were exactly the same']

def main():
    parser = argparse.ArgumentParser(description = __doc__, formatter_class = argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--weapons', nargs = '+', choices = WEAPONS, default = list(WEAPONS))
    parser.add_argument('--rounds', nargs = '+', type = int, default = [1])
    parser.add_argument('--seeds', nargs = '+', type = int, default = [1])
    parser.add_argument('--upgrades', default = '', help = 'one letter each: h health, e energy, d damage, s speed, o dodge more often, l luck, c cheaper spells, m more healing, k health per kill, r spells reach further, t attackers take damage, b longer combos, p fireballs go through monsters, a dodging hurts; for example hdd')
    parser.add_argument('--no-dodge', action = 'store_true')
    parser.add_argument('--simple', action = 'store_true', help = 'never use frost or the healing pool, nor leave circles on purpose')
    parser.add_argument('--difficulty', choices = DIFFICULTIES, default = 'Normal')
    parser.add_argument('--seconds', type = int, default = 420, help = 'game time limit')
    parser.add_argument('--against', metavar = 'COMMIT', help = 'play the same games with the version of this commit or branch first, and compare')
    parser.add_argument('--jobs', type = int, default = 3, help = 'games at the same time')
    args = parser.parse_args()
    if not set(args.upgrades) <= set(UPGRADE_LETTERS):
        parser.error('--upgrades takes only the letters ' + ', '.join(UPGRADE_LETTERS))
    games = [(weapon, number, args.upgrades, seed, not args.no_dodge, args.seconds, args.difficulty, args.simple)
             for number, seed, weapon in itertools.product(args.rounds, args.seeds, args.weapons)]
    before = []
    if args.against:
        words = [f'--{name}={value}' for name, value in (('upgrades', args.upgrades), ('difficulty', args.difficulty), ('seconds', args.seconds), ('jobs', args.jobs))]
        words += ['--weapons', *args.weapons, '--rounds', *map(str, args.rounds), '--seeds', *map(str, args.seeds)]
        words += ['--no-dodge'] * args.no_dodge + ['--simple'] * args.simple
        before = play_other(args.against, words)
        print(f'With {args.against}:', *before, 'With the files as they are now:', sep = '\n', flush = True)
    # a new process per game: the clock and random numbers of one must not affect the next
    with multiprocessing.Pool(args.jobs, maxtasksperchild = 1) as pool:
        lines = []
        for line in pool.imap(play, games):
            lines.append(line)
            print(line, flush = True)
    print(*(compare(before, lines) if args.against else summary(lines)), sep = '\n')

if __name__ == '__main__':
    main()
