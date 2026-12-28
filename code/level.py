import pygame
from random import Random, choice, randint, random, sample, uniform

from settings import *
from camera import YSortCameraGroup
from barrel import Barrel
from chest import Chest
from tile import Tile
from shrine import Shrine
from spring import Spring
from player import Player
from enemy import Enemy
from ui import UI
from particles import Bolt, Effect, FloatingNumber, Ghost, ring_frames
from pickup import EnergyStar, HealingLeaf, PowerStar, ShieldStar
from rounds import has_bounty
from rounds import boss_of, golden_ones, growth, is_evening, is_foggy, is_night, is_rainy, line_up, preview, variants
from navigation import Navigator
from minimap import MiniMap
from obstacles import ObstacleGroup
from challenge import Challenge
from hazards import Hazard, Hazards
from magic import ReturnedFlame
import controls
import gameclock
import goals
import highscore
import loot
import options
import sound
from support import *

class Level:
    def __init__(self, round_number = 1, score = 0, difficulty = 'Normal'):
        self.round_number = round_number
        self.beginning = None # what a round after the first was started with
        self.difficulty = difficulty
        self.toughness, self.reward = DIFFICULTIES[difficulty]
        self.night = is_night(round_number)
        self.evening = is_evening(round_number)
        self.rain = is_rainy(round_number)
        self.fog = is_foggy(round_number)

        # get display surface
        self.display_surface = pygame.display.get_surface()

        # sprite group setup
        self.visible_sprites = YSortCameraGroup()
        self.obstacle_sprites = ObstacleGroup()
        self.enemy_sprites = pygame.sprite.Group()
        self.grass_sprites = pygame.sprite.Group()
        self.pickup_sprites = pygame.sprite.Group()
        self.number_sprites = pygame.sprite.Group() # drawn on top of everything in the world
        self.flame_sprites = pygame.sprite.Group() # thrown by monsters
        self.second_hits = [] # of a rapier's finishing blows: (when, monster, damage)
        self.grass_fires = {} # burning grass -> (when it is gone, how many steps it still spreads)
        self.flame_sprites.last_throw = -THROW_GAP # when a monster last began to throw

        self.hazards = Hazards()
        self.next_strike = gameclock.now() + STORM_GAP[1]

        # sprite setup
        self.create_map()
        self.navigator = Navigator(self.obstacle_sprites)
        self.map = MiniMap(self.visible_sprites.floor_rect.size,
                           [sprite for sprite in self.obstacle_sprites if sprite not in self.grass_sprites])

        self.barrel_sprites = pygame.sprite.Group()
        self.shrine = None
        self.blessing = 1 # multiplies the player's damage, once the shrine has been used
        if round_number > 1:
            places = self.open_places()
            self.place_barrels(places) # after the map was drawn, since they do not stay
            self.place_shrine(places)

        self.ui = UI()
        self.score = score
        self.best_before = highscore.load_bests().get(difficulty, 0) # the best score on this difficulty when this round began
        self.play_time = 0 # seconds
        self.announce_frames = ANNOUNCE_FRAMES
        self.fade_frames = FADE_FRAMES
        self.bounty = self.choose_bounty() if has_bounty(round_number) else None # the marked monster
        self.bounty_won = False
        self.hunt = False # are the last monsters coming for the player?
        self.hunt_frames = 0 # of telling so
        self.boss_frames = None # of telling that the boss has seen the player; None before that
        self.goals_known = goals.reached()
        self.goals_reached = [] # texts of those reached in this round
        self.goal_lines = [] # what is told about the last of them
        self.goal_frames = 0 # of telling it
        self.kills = {} # by kind of monster
        self.weapons_used = set() # in hand when a monster died
        self.special_kills = set() # names of special powers
        self.best_thunder = 0 # the most monsters struck by one
        self.hazard_kills = 0 # by lightning or explosions
        self.best_blast = 0 # the most monsters defeated by one of those
        self.slams = 0 # monsters knocked into scenery
        self.lowest_health = 1 # share of full health
        self.earned = {'monsters': 0, 'quick kills': 0, 'chest': 0, 'bounty': 0} # points in this round, before the bonuses at its end
        self.combo = 0 # kills in quick succession
        self.last_kill = 0
        self.best_combo = 0
        self.challenge = Challenge(self) if round_number > 1 else None
        self.series = 0 # challenges met in a row, over the rounds
        self.result = None
        self.offers = [] # upgrades to choose from after winning
        self.swapped = False # has the player paid for others?
        self.won_frames = 0 # since the last monster died
        self.kept_grade = None # of a win that was saved before an upgrade was chosen

        self.death_played = False
        self.death_sound = sound.load('./audio/death.wav', 1)

    def won(self):
        return not self.enemy_sprites and self.player.health > 0

    def can_upgrade(self):
        # number keys also choose weapons, so ignore them for a moment after the win
        return self.won() and self.won_frames >= UPGRADE_DELAY

    def swap_cost(self):
        return 0 if self.boss else SWAP_COST # a gift after a boss

    def can_swap(self):
        return self.can_upgrade() and not self.swapped and self.score >= self.swap_cost()

    def swap_offers(self):
        """Three other upgrades, for points."""
        self.swapped = True
        self.score -= self.swap_cost()
        self.result = [f'Score {self.score}' if line.startswith('Score ') else line for line in self.result]
        self.offers = sample([name for name in self.open_upgrades() if name not in self.offers], UPGRADES_OFFERED)
        self.keep_win()

    def open_upgrades(self):
        """Those that can still be chosen; all of them once too few are left."""
        left = [name for name in UPGRADES if self.player.taken(name) < UPGRADE_LIMIT]
        return left if len(left) >= 2 * UPGRADES_OFFERED else list(UPGRADES)

    def describe_offer(self, name):
        text, step, _ = UPGRADES[name]
        return f'{text} ({self.player.amount(name)} to {self.player.amount(name, step)})'

    def lost(self):
        return self.player.health <= 0

    def finished(self):
        return self.won() or self.lost()

    def next_round(self, upgrade):
        progress = {'round': self.round_number + 1, 'score': self.score, 'difficulty': self.difficulty, 'series': self.series, **self.player.gear()}
        progress['upgrades'][upgrade] += UPGRADES[upgrade][1]
        highscore.save_progress(progress)
        return Level.resume(progress)

    @classmethod
    def resume(cls, progress):
        """Start the round described by the save file."""
        if progress.get('offers'):
            return cls.back_to_win(progress)
        level = cls(progress['round'], progress['score'], progress['difficulty'])
        level.player.equip(progress)
        level.series = progress.get('series', 0) # none in older saves
        level.beginning = progress
        return level

    def keep_win(self):
        """Save a won round, so that closing the game before choosing an upgrade loses nothing."""
        highscore.save_progress({'round': self.round_number + 1, 'score': self.score, 'difficulty': self.difficulty, 'series': self.series, **self.player.gear(),
                                 'offers': self.offers, 'swapped': self.swapped, 'grade': self.grade()})

    @classmethod
    def back_to_win(cls, progress):
        """The end of a won round, where an upgrade is still to be chosen."""
        level = cls(progress['round'] - 1, progress['score'], progress['difficulty'])
        level.player.equip(progress)
        level.series = progress.get('series', 0) # with that round
        for enemy in level.enemy_sprites.sprites():
            enemy.kill()
        level.bounty = None # settled before
        level.offers, level.swapped, level.kept_grade = progress['offers'], progress['swapped'], progress['grade']
        level.result = [f'You won round {level.round_number}', f'Score {level.score}'] # settled before
        return level

    def again(self):
        """The same round from its start."""
        return Level.resume(self.beginning) if self.beginning else Level(difficulty = self.difficulty)

    def finish(self):
        """Settle the score once, and return the lines for the end screen."""
        if self.result is None:
            self.result = []
            highscore.add_totals(self.kills)
            highscore.add_stats(self.won(), self.play_time, self.round_number, self.boss and not self.boss.alive())
            if self.won():
                bonus = round(max(0, TIME_BONUS - int(self.play_time) * TIME_BONUS_LOSS) * self.reward)
                self.score += bonus
                record = ' - your fastest' if highscore.submit_time(int(self.play_time), self.difficulty) else ''
                self.result.append(f'Time {clock_time(self.play_time)}{record} - bonus {bonus}')
                left = len(self.pickup_sprites)
                if left:
                    bonus = round(LEFTOVER_BONUS * self.reward) * left
                    self.score += bonus
                    self.result.append(f'{left} {"leaf or star" if left == 1 else "leaves and stars"} not needed - bonus {bonus}')
                if self.player.hits_taken == 0:
                    bonus = round(UNTOUCHED_BONUS * self.reward)
                    self.score += bonus
                    self.result.append(f'Not hit once - bonus {bonus}')
                if self.challenge:
                    met = self.challenge.met()
                    bonus = self.challenge_bonus() if met else 0
                    self.series = self.series + 1 if met else 0
                    self.score += bonus
                    self.result.append(f'{self.challenge.text} - bonus {bonus}' if met else f'Challenge missed: {self.challenge.text}')
            else:
                if self.round_number > 1: # a new game that ends in round 1 leaves an older saved round alone
                    highscore.save_progress(None)
                if self.player.hurt_by:
                    highscore.add_death(self.player.hurt_by)
                place = highscore.record_run(self.score, self.round_number, self.difficulty)
                if place:
                    self.result.append(f'Number {place} of your best runs')
            self.result += self.summary()
            parts = [f'{what} {points}' for what, points in self.earned.items() if points]
            if parts:
                self.result.append(f"Points for {' - '.join(parts)}")
            self.result.append(f'Score {self.score}')
            new = self.goals_reached + goals.check(self)
            if new:
                self.result.append(f'Goal reached: {", ".join(new)}')
            on = f'on {self.difficulty.lower()}'
            self.result.append('New best score!' if highscore.submit(self.score, self.difficulty)
                               else f'New best score {on}!' if self.score > self.best_before else f'Best {on} {self.best_before}')
        return self.result

    def challenge_bonus(self):
        """What this round's challenge is worth; more after others were met."""
        return round((CHALLENGE_BONUS + SERIES_BONUS * min(self.series, SERIES_LIMIT - 1)) * self.reward)

    def grade(self):
        """How well the round was won, as a letter."""
        if self.kept_grade:
            return self.kept_grade
        steps = self.player.hits_taken // GRADE_HITS + sum(self.play_time > limit for limit in GRADE_TIMES)
        if self.challenge and not self.challenge.met():
            steps += 1
        return GRADES[min(steps, len(GRADES) - 1)]

    def so_far(self):
        """For the pause screen: how the round is going."""
        hits = self.player.hits_taken
        return f"Time {clock_time(self.play_time)} - {hits} {'hit' if hits == 1 else 'hits'} taken - grade {self.grade()} so far"

    def summary(self):
        """How the round went, as lines of text."""
        def count(number, one, many):
            return f'{number} {one if number == 1 else many}'
        player = self.player
        lines = [' - '.join((count(player.hits_taken, 'hit taken', 'hits taken'),
                             count(player.dodged_attacks, 'attack dodged', 'attacks dodged'),
                             count(self.best_combo, 'monster in a row', 'monsters in a row')))]
        if self.lost():
            by = f'Defeated by {player.hurt_by} - ' if player.hurt_by else ''
            lines.insert(0, f'{by}{count(len(self.enemy_sprites), "monster", "monsters")} left in round {self.round_number}')
            if player.hurt_by:
                lines.insert(1, 'Tip: ' + next(tip for words, tip in DEATH_TIPS.items() if words in player.hurt_by))
        return lines

    def leave(self):
        """Count the monsters defeated in a round that is left before its end."""
        if self.result is None and self.kills:
            highscore.add_totals(self.kills)
            highscore.add_stats(False, self.play_time, self.round_number, self.boss and not self.boss.alive())
            self.kills = {}
        if self.result is None:
            goals.check(self)

    def look_at_goals(self):
        """Once a second: save and tell the long-term goals that need no win."""
        if round(self.play_time * FPS) % FPS:
            return
        new = [name for name in goals.EARLY if name not in self.goals_known and goals.GOALS[name][1](self)]
        if new:
            self.goals_known += new
            texts = goals.check(self, new)
            self.goals_reached += texts
            self.goal_lines = [part for text in texts for part in self.ui.wrap(f'Goal reached: {text}')]
            self.goal_frames = ANNOUNCE_FRAMES

    def create_map(self):
        layouts = {
            'boundary' : import_csv_layout('./map/map_FloorBlocks.csv'),
            'grass'    : import_csv_layout('./map/map_Grass.csv'),
            'object'   : import_csv_layout('./map/map_Objects.csv'),
            'entity'   : import_csv_layout('./map/map_Entities.csv')
        }

        graphics = {
            'grass'  : import_folder('./graphics/grass'),
            'object' : import_folder('./graphics/objects')
        }
        spawns = []
        for style, layouts in layouts.items():
            for row_index, row in enumerate(layouts):
                for col_index, col in enumerate(row):
                    if col != '-1':
                        x = col_index * TILESIZE
                        y = row_index * TILESIZE
                        
                        if style == 'boundary':
                            Tile( (x,y), [self.obstacle_sprites], 'invisible' )
                        if style == 'grass':
                            random_grass_image = choice(graphics['grass'])
                            Tile( (x,y), [self.visible_sprites, self.obstacle_sprites, self.grass_sprites], 'grass', random_grass_image )
                        if style == 'object':
                            surf = graphics['object'][int(col)]
                            Tile( (x,y), [self.visible_sprites, self. obstacle_sprites], 'object', surf )
                        if style == 'entity':
                            if col == PLAYER_ID:
                                self.player = Player((x,y), [self.visible_sprites], self.obstacle_sprites)
                            else:
                                spawns.append((MONSTER_IDS[col], (x,y)))

        if self.rain:
            self.player.fire_reach = RAIN_FIRE

        # where a monster starts, so it can be reached; another place each round
        home = pygame.math.Vector2(self.player.rect.topleft)
        far = [pos for _, pos in spawns if home.distance_to(pos) >= SPRING_DISTANCE]
        x, y = far[self.round_number * 13 % len(far)]
        self.spring = Spring((x + TILESIZE // 2, y + TILESIZE // 2), [self.visible_sprites])
        far.remove((x, y))
        x, y = far[(self.round_number * 7 + 3) % len(far)]
        self.chest = Chest((x + TILESIZE // 2, y + TILESIZE // 2), [self.visible_sprites])

        self.boss = None
        spawns = line_up(self.round_number, spawns, self.player.rect.topleft)
        boss_place = 0 if boss_of(self.round_number) else None
        golden = sample([i for i in range(len(spawns)) if i != boss_place], golden_ones(self.round_number))
        for number, (name, pos) in enumerate(spawns):
            is_boss = number == boss_place
            enemy = self.add_enemy(name, pos, is_boss, number in golden)
            if is_boss:
                self.boss = enemy
        for kind in VARIANTS:
            ordinary = [enemy for enemy in self.enemy_sprites if enemy.name == kind and not enemy.boss and not enemy.golden]
            for enemy in ordinary[:variants(self.round_number, kind)]:
                enemy.become_special()
        if self.night:
            self.put_to_sleep()

    def open_places(self):
        """Middles of tiles in the open that can be reached, in an order that depends only on the round."""
        ways = Navigator(self.obstacle_sprites, 10 ** 4)
        ways.update(self.player.hitbox.center)
        # with nothing on any side, whatever stands there cannot close a way
        cells = sorted((x, y) for x, y in ways.steps if all((x + i, y + j) in ways.steps for i in (-1, 0, 1) for j in (-1, 0, 1)))
        Random(self.round_number).shuffle(cells) # a separate one, which leaves all other chances alone
        places = [pygame.math.Vector2(x * TILESIZE + TILESIZE // 2, y * TILESIZE + TILESIZE // 2) for x, y in cells]
        taken = [self.spring.rect.center, self.chest.rect.center, *(enemy.pos for enemy in self.enemy_sprites)]
        return [place for place in places if all(place.distance_to(other) >= 2 * TILESIZE for other in taken)]

    def place_barrels(self, places):
        used = [self.player.pos]
        for place in places:
            if len(self.barrel_sprites) < BARRELS and all(place.distance_to(other) >= BARREL_DISTANCE for other in used):
                Barrel(place, [self.visible_sprites, self.obstacle_sprites, self.barrel_sprites])
                used.append(place)

    def place_shrine(self, places):
        others = [barrel.rect.center for barrel in self.barrel_sprites]
        place = next(place for place in places if place.distance_to(self.player.pos) >= SPRING_DISTANCE
                     and all(place.distance_to(other) >= BARREL_DISTANCE / 2 for other in others))
        self.shrine = Shrine(place, [self.visible_sprites, self.obstacle_sprites])

    def shrine_cost(self):
        return round(self.player.max_health * SHRINE_COST)

    def shrine_refuses(self):
        """Why the shrine would do nothing now, as text, or None."""
        if any(enemy.alert and enemy.pos.distance_to(self.shrine.rect.center) <= SHRINE_PEACE for enemy in self.enemy_sprites):
            return 'The shrine does nothing while monsters are after you'
        if self.player.health <= self.shrine_cost():
            return 'You are too weak for the shrine'
        return None

    def shrine_hint(self):
        """What the shrine offers, for a player who stands near it."""
        if not self.shrine or self.shrine.used or self.player.pos.distance_to(self.shrine.rect.center) > SHRINE_NEAR:
            return None
        return self.shrine_refuses() or f'Strike the shrine: {self.shrine_cost()} health for {SHRINE_DAMAGE - 1:.0%} more damage'

    def visit_shrine(self):
        """A swing at the shrine accepts its trade."""
        weapon = self.player.weapon
        if not weapon or not self.shrine or self.shrine.used or not weapon.swing.rect.colliderect(self.shrine.rect) or self.shrine_refuses():
            return
        self.shrine.use()
        self.player.health -= self.shrine_cost()
        self.blessing = SHRINE_DAMAGE
        Effect('nova', self.shrine.rect.center, self.visible_sprites)

    def light_barrel(self, barrel):
        if barrel.light():
            damage = round(BARREL_MONSTER_DAMAGE * growth(self.round_number)[0])
            self.hazards.append(Hazard(barrel.rect.center, BARREL_RADIUS, BARREL_FUSE, BARREL_DAMAGE, damage, 'an exploding barrel', 'smoke_orange'))

    def strike_barrels(self):
        """Swings, spells, flames and charging monsters light them."""
        now = gameclock.now()
        strikes = [spell.rect.inflate(-10, -20) for spell in self.player.spell_sprites] + [flame.hitbox for flame in self.flame_sprites]
        strikes += [enemy.hitbox.inflate(CHARGE_WIDTH, CHARGE_WIDTH) for enemy in self.enemy_sprites
                    if CHARGE_WINDUP <= now - enemy.charge_start <= CHARGE_WINDUP + CHARGE_TIME] # also when it stopped here
        if self.player.weapon:
            strikes.append(self.player.weapon.swing.rect)
        for barrel in self.barrel_sprites:
            if barrel.hitbox.collidelist(strikes) >= 0:
                self.light_barrel(barrel)

    def choose_bounty(self):
        """An ordinary monster, neither near the start nor at the other end of the map."""
        ordinary = [enemy for enemy in self.enemy_sprites if not (enemy.boss or enemy.golden or enemy.variant)]
        return sorted(ordinary, key = lambda enemy: self.player.pos.distance_to(enemy.pos))[len(ordinary) // 2]

    def settle_bounty(self, enemy):
        """The first monster defeated decides about it."""
        if not self.bounty:
            return
        self.bounty_won = enemy is self.bounty
        self.bounty = None
        points = round(BOUNTY_SCORE * self.reward) if self.bounty_won else 0
        self.score += points
        self.earned['bounty'] += points
        FloatingNumber(f'Bounty +{points}' if points else 'The bounty is gone', '#ffd75e' if points else '#a9b4bd', enemy.rect.move(0, -24).midtop, self.number_sprites, 90)

    def put_to_sleep(self):
        ordinary = [enemy for enemy in self.enemy_sprites if not (enemy.boss or enemy.golden or enemy.variant)]
        for enemy in ordinary[::NIGHT_SLEEPERS]:
            enemy.asleep = True

    def add_enemy(self, name, pos, boss = False, golden = False):
        health, damage = growth(self.round_number)
        enemy = Enemy(name, pos, [self.visible_sprites, self.enemy_sprites], self.obstacle_sprites, self.flame_sprites,
                      self.toughness * health, self.toughness * damage, boss, golden)
        if self.night:
            enemy.stats['notice_radius'] *= NIGHT_SIGHT
        if self.fog:
            enemy.stats['notice_radius'] *= FOG_SIGHT
            if enemy.stats.get('throws'):
                enemy.stats['attack_radius'] = min(enemy.stats['attack_radius'], enemy.stats['notice_radius']) # not at what it cannot see
        if self.rain and enemy.stats.get('throws'):
            enemy.fire_reach = RAIN_FIRE
            enemy.stats['attack_radius'] *= RAIN_FIRE # it comes closer before throwing
        return enemy

    def hit_enemy(self, enemy, damage, swing, source, finisher = False, push = 1, sneak = SNEAK_DAMAGE, own = True):
        """Hurt a monster, and settle everything that follows if it dies. Upgrades count only for the player's own hits."""
        health = enemy.health
        if finisher:
            damage *= FINISHER_DAMAGE
        stunned = enemy.stunned()
        if stunned:
            damage *= STUNNED_DAMAGE
        blocked = enemy.variant == 'stony' and not stunned
        if blocked:
            damage *= STONY_SHARE
        unnoticed = sneak > 1 and not enemy.alert and not enemy.boss
        if unnoticed:
            damage *= sneak
        points = enemy.take_damage(round(damage * (self.player.damage_factor() * self.blessing if own else 1)), swing, source, push * (FINISHER_KNOCKBACK if finisher else 1))
        if points and enemy.variant:
            self.special_kills.add(enemy.variant)
        if points and isinstance(swing, Hazard):
            self.hazard_kills += 1
            swing.kills += 1
            self.best_blast = max(self.best_blast, swing.kills)
        if points and own:
            self.weapons_used.add(self.player.weapon_name)
        if points:
            self.settle_bounty(enemy)
            self.kills[enemy.name] = self.kills.get(enemy.name, 0) + 1
            self.combo = self.current_combo() + 1
            self.best_combo = max(self.best_combo, self.combo)
            self.last_kill = gameclock.now()
            self.player.drain()
            if self.combo > 1:
                self.player.gain_energy(COMBO_ENERGY)
            gained = round(points * self.combo_factor() * self.reward)
            self.score += gained
            plain = round(points * self.reward)
            self.earned['monsters'] += plain
            self.earned['quick kills'] += gained - plain
            FloatingNumber(f'+{gained}', '#9dff7a', enemy.rect.midtop, self.number_sprites, 60)
        if enemy.health < health:
            self.player.sneak_attacks += unnoticed and own
        strong = (finisher or stunned or unnoticed) and not blocked
        if enemy.health < health and options.on('numbers'):
            FloatingNumber(health - enemy.health, '#a9b4bd' if blocked else '#ffd75e' if strong else 'white', enemy.hitbox.midtop, self.number_sprites, size = 28 if strong else 20)
        if enemy.variant == 'fiery' and not enemy.alive():
            self.hazards.append(Hazard(enemy.hitbox.center, BLAST_RADIUS, BLAST_DELAY, BLAST_DAMAGE, BLAST_MONSTER_DAMAGE, enemy.title(), 'smoke_orange'))
        if enemy.boss and not enemy.alive():
            self.player.heal(self.player.max_health) # the reward for a boss
            self.end_attacks_of(enemy)
        elif not enemy.alive():
            loot.leave(enemy, self.player.luck, [self.visible_sprites, self.pickup_sprites])

    def end_attacks_of(self, boss):
        """Ink and flames that a giant has sent out vanish with it."""
        title = boss.title()
        for hazard in [hazard for hazard in self.hazards if hazard.cause == title]:
            self.hazards.remove(hazard)
            Effect('smoke', hazard.pos, self.visible_sprites)
        for flame in [flame for flame in self.flame_sprites if flame.thrower == title]:
            flame.kill()
            Effect('smoke_orange', flame.rect.center, self.visible_sprites)

    def current_combo(self):
        return self.combo if gameclock.now() - self.last_kill < COMBO_TIME + self.player.combo_time else 0

    def combo_left(self):
        """How much of the time for the next quick kill is left, from 1 to 0."""
        return max(0, 1 - (gameclock.now() - self.last_kill) / (COMBO_TIME + self.player.combo_time)) if self.combo else 0

    def combo_factor(self):
        return 1 + COMBO_STEP * (max(1, min(self.current_combo(), COMBO_LIMIT)) - 1)

    def collect_pickups(self):
        # they stay on the ground until they are needed
        me = pygame.math.Vector2(self.player.hitbox.center)
        for item in self.pickup_sprites.sprites():
            if self.player.health <= 0 or not item.needed(self.player):
                continue
            if item.wanted(self.player) and me.distance_to(item.rect.center) <= PICKUP_PULL:
                item.drift(me)
            if item.hitbox.colliderect(self.player.hitbox):
                item.give(self.player)
                Effect('sparkle', item.rect.center, self.visible_sprites)
                item.kill()

    def visit_spring(self):
        if self.spring.helps(self.player):
            self.spring.use(self.player)

    def visit_chest(self):
        if self.chest.opened or self.lost() or not self.chest.rect.colliderect(self.player.hitbox):
            return
        self.chest.open()
        points = round(CHEST_SCORE * self.reward)
        self.score += points
        self.earned['chest'] += points
        FloatingNumber(f'+{points}', '#9dff7a', self.chest.rect.midtop, self.number_sprites, 60)
        choice((EnergyStar, PowerStar, ShieldStar))((self.chest.rect.centerx, self.chest.rect.bottom + 24), [self.visible_sprites, self.pickup_sprites])

    def player_attack(self):
        if self.player.weapon:
            weapon = WEAPONS[self.player.weapon_name]
            damage = weapon['damage'] * (DASH_STRIKE_DAMAGE if self.player.dash_strike else 1)
            for enemy in pygame.sprite.spritecollide(self.player.weapon.swing, self.enemy_sprites, False):
                # images have empty corners, so check that the drawn pixels really touch
                if not pygame.sprite.collide_mask(self.player.weapon.swing, enemy):
                    continue
                if self.player.landed():
                    self.player.gain_energy(weapon.get('energy', 0))
                    if self.player.finisher:
                        self.player.gain_energy(weapon.get('more_energy', 0))
                new = self.player.attack_time not in enemy.recent_hits
                if weapon.get('interrupts') and new:
                    enemy.interrupt()
                self.hit_enemy(enemy, damage, self.player.attack_time, self.player.hitbox.center, self.player.finisher,
                               weapon.get('push', 1), weapon.get('sneak', SNEAK_DAMAGE))
                if new and self.player.finisher:
                    self.show_blow(enemy.hitbox.center)
                if new and self.player.finisher and 'stuns' in weapon:
                    enemy.stun(weapon['stuns'])
                if new and self.player.finisher and 'again' in weapon:
                    self.second_hits.append((gameclock.now() + AGAIN_TIME, enemy, damage * weapon['again']))

    def hit_again(self):
        """The second hit of a rapier's finishing blow follows the monster, wherever the first one pushed it."""
        due = [hit for hit in self.second_hits if gameclock.now() >= hit[0]]
        self.second_hits = [hit for hit in self.second_hits if hit not in due]
        for _, enemy, damage in due:
            if enemy.alive():
                Effect('sparkle', enemy.hitbox.center, self.visible_sprites)
                self.hit_enemy(enemy, damage, object(), enemy.hitbox.center, True, push = 0, sneak = 1)

    def show_blow(self, place):
        """A finishing blow is felt as well as seen, unless the player has switched that off."""
        if options.on('flashing'):
            Effect('ring', place, self.visible_sprites, 0.5, ring_frames())
        if options.on('shake'):
            self.visible_sprites.shake = max(self.visible_sprites.shake, BLOW_SHAKE)
            controls.rumble(0.3, 80)

    def return_flames(self):
        """A swing that begins just as a flame arrives sends it back."""
        player = self.player
        if not player.weapon or gameclock.now() - player.attack_time > WEAPONS[player.weapon_name].get('returns', RETURN_TIME):
            return
        for flame in self.flame_sprites.sprites():
            if flame.hitbox.colliderect(player.weapon.swing.rect):
                flame.kill()
                ReturnedFlame(flame, [self.visible_sprites, player.spell_sprites])
                Effect('sparkle', flame.rect.center, self.visible_sprites)
                player.returned_flames += 1

    def cut_grass(self, blade):
        cut = pygame.sprite.spritecollide(blade, self.grass_sprites, True)
        for grass in cut:
            Effect(f'leaf{randint(1, 6)}', grass.rect.center, self.visible_sprites)
            if random() < GRASS_ENERGY_CHANCE * self.player.luck:
                self.player.gain_energy(GRASS_ENERGY)
                Effect('sparkle', grass.rect.center, self.visible_sprites)
            if self.player.health < self.player.max_health and random() < GRASS_LEAF_CHANCE * self.player.luck:
                HealingLeaf(grass.rect.center, [self.visible_sprites, self.pickup_sprites])
        return cut

    def set_fire(self, places, steps):
        """Fire jumps to the grass next to these places."""
        if self.rain or steps <= 0:
            return
        for place in places:
            for grass in self.grass_sprites:
                if grass not in self.grass_fires and grass.rect.inflate(20, 20).colliderect(place):
                    self.grass_fires[grass] = gameclock.now() + GRASS_FIRE_GAP, steps - 1

    def burn_grass(self):
        for grass, (end, steps) in list(self.grass_fires.items()):
            if gameclock.now() < end:
                continue
            del self.grass_fires[grass]
            if not grass.alive():
                continue # cut before it burned
            grass.kill() # and leaves nothing
            Effect('flame/frames', grass.rect.center, self.visible_sprites)
            for enemy in self.enemy_sprites:
                if enemy.hitbox.colliderect(grass.rect.inflate(24, 24)):
                    enemy.ignite()
            self.set_fire([grass.rect], steps)

    def spell_hits(self):
        for spell in self.player.spell_sprites:
            touched = [enemy for enemy in pygame.sprite.spritecollide(spell, self.enemy_sprites, False)
                       if spell.mark not in enemy.recent_hits and pygame.sprite.collide_mask(spell, enemy)]
            for enemy in touched:
                # the spell itself marks the hit, and pushes the way it was flying
                damage = spell.damage
                if spell.burns and enemy.chilled():
                    damage *= MELT_DAMAGE
                    enemy.chilled_until = 0
                    Effect('smoke', enemy.rect.center, self.visible_sprites) # steam
                self.hit_enemy(enemy, damage, spell.mark, enemy.hitbox.center - spell.direction)
                if spell.burns and not self.rain:
                    enemy.ignite()
            if touched and spell.mark == self.player.attack_time:
                self.player.landed() # a wave is part of its swing, also when the blade itself hits nothing
            cut = [] if touched else self.cut_grass(spell)
            if spell.burns:
                self.set_fire([grass.rect for grass in cut], GRASS_FIRE_STEPS)
            if touched and spell.pierces > 0:
                spell.pierces -= 1
                touched = [] # it flies on, unless something else stops it
            if touched or cut or self.obstacle_sprites.touching(spell.body()):
                Effect('smoke_orange', spell.rect.center, self.visible_sprites)
                spell.kill()

    def dodge_hits(self):
        """With the upgrade, a dodge hurts the monsters it goes through."""
        player = self.player
        if not player.dodge_hit or not player.dodging():
            return
        for enemy in self.enemy_sprites.sprites():
            if enemy.hitbox.colliderect(player.hitbox):
                self.hit_enemy(enemy, player.dodge_hit, ('dodge', player.dodge_time), player.hitbox.center, sneak = 1, own = False)

    def trample(self):
        """A charging monster also hurts the others in its way."""
        for charger in [enemy for enemy in self.enemy_sprites if enemy.charge_way]:
            area = charger.hitbox.inflate(CHARGE_WIDTH, CHARGE_WIDTH)
            for enemy in self.enemy_sprites.sprites():
                if enemy is not charger and not enemy.boss and area.colliderect(enemy.hitbox):
                    # once per charge
                    self.hit_enemy(enemy, charger.stats['damage'], (charger, charger.charge_start), charger.hitbox.center, sneak = 1, own = False)

    def thorn_hits(self):
        attackers, self.player.attackers = self.player.attackers, []
        for enemy in attackers:
            if self.player.thorns and enemy.alive():
                self.hit_enemy(enemy, self.player.thorns, object(), self.player.hitbox.center, sneak = 1, own = False)

    def slam_enemies(self):
        for enemy in self.enemy_sprites.sprites():
            if enemy.slammed:
                enemy.slammed = False
                self.slams += 1
                Effect('smoke2', enemy.hitbox.center, self.visible_sprites)
                self.hit_enemy(enemy, WALL_DAMAGE, object(), enemy.hitbox.center, push = 0, sneak = 1, own = False)

    def burn_enemies(self):
        for enemy in self.enemy_sprites.sprites():
            if enemy.burns_now():
                Effect('flame/frames', enemy.rect.center, self.visible_sprites, 0.4)
                self.hit_enemy(enemy, BURN_DAMAGE, object(), enemy.hitbox.center, push = 0, sneak = 1) # fire surprises nobody

    def thunder_hits(self):
        if not self.player.thunder:
            return
        self.player.thunder = False
        strike = object() # marks the hits as one attack
        reach = THUNDER_RANGE * (RAIN_THUNDER if self.rain else 1) * self.player.spell_reach
        me = pygame.math.Vector2(self.player.hitbox.center)
        struck = [enemy for enemy in self.enemy_sprites if me.distance_to(enemy.hitbox.center) <= reach]
        for enemy in struck: # those it jumps to are added at the end, and may pass it on in turn
            if enemy.chilled():
                for other in self.enemy_sprites:
                    if other not in struck and enemy.pos.distance_to(other.pos) <= THUNDER_JUMP:
                        struck.append(other)
                        Bolt(enemy.rect.center, other.rect.center, [self.visible_sprites])
        self.best_thunder = max(self.best_thunder, len(struck))
        for enemy in struck:
            Effect('thunder', enemy.rect.center, self.visible_sprites, 0.3)
            enemy.interrupt()
            self.hit_enemy(enemy, THUNDER_DAMAGE, strike, me)

    def frost_hits(self):
        if not self.player.frost:
            return
        self.player.frost = False
        me = pygame.math.Vector2(self.player.hitbox.center)
        for enemy in self.enemy_sprites:
            if me.distance_to(enemy.hitbox.center) <= FROST_RANGE * self.player.spell_reach:
                enemy.chill()
        for flame in self.flame_sprites.sprites():
            if me.distance_to(flame.pos) <= FROST_RANGE * self.player.spell_reach:
                Effect('smoke', flame.rect.center, self.visible_sprites)
                flame.kill()

    def flame_hits(self):
        for flame in self.flame_sprites:
            if flame.hitbox.colliderect(self.player.hitbox):
                if self.player.dodging():
                    self.player.avoid()
                    continue # rolls right through it
                if self.player.take_damage(flame.damage):
                    self.player.remember_hit(flame.thrower, self.player.pos - flame.direction * 100)
                    if flame.chills:
                        self.player.chilled_until = gameclock.now() + CHILL_TIME
                    Effect(flame.effect, self.player.rect.center, self.visible_sprites)
                flame.kill()
            elif self.obstacle_sprites.touching(flame.hitbox):
                Effect('smoke_orange', flame.rect.center, self.visible_sprites)
                flame.kill()

    def send_for_help(self):
        """A badly hurt monster that fights alone runs to another of its kind that has not noticed the player."""
        for enemy in [enemy for enemy in self.enemy_sprites if enemy.wants_help()]:
            if any(other is not enemy and other.alert and enemy.pos.distance_to(other.pos) <= FLEE_ALONE for other in self.enemy_sprites):
                continue
            to_player = self.player.pos - enemy.pos
            friends = [other for other in self.enemy_sprites if other.name == enemy.name and not other.alert and not other.boss
                       and enemy.pos.distance_to(other.pos) <= FLEE_RANGE
                       and to_player.dot(other.pos - enemy.pos) <= 0 # not past the player
                       and self.navigator.clear_line(enemy.hitbox.center, other.hitbox.center, enemy.hitbox.size)]
            if friends:
                enemy.flee_to(min(friends, key = lambda other: enemy.pos.distance_to(other.pos)))
                FloatingNumber('Help!', '#ffd75e', enemy.rect.midtop, self.number_sprites)

    def guard_healers(self):
        """Healing monsters stay behind as long as one that does not heal fights beside them."""
        for healer in [enemy for enemy in self.enemy_sprites if enemy.variant == 'healing']:
            healer.guarded = any(enemy.alert and enemy.variant != 'healing' and healer.pos.distance_to(enemy.pos) <= HEALING_RANGE
                                 for enemy in self.enemy_sprites)

    def heal_monsters(self):
        now = gameclock.now()
        for healer in self.enemy_sprites:
            if healer.variant != 'healing' or not healer.alert or healer.stunned() or now - healer.last_healing < HEALING_GAP:
                continue
            hurt = [enemy for enemy in self.enemy_sprites if enemy is not healer and enemy.health < enemy.stats['health']
                    and healer.pos.distance_to(enemy.pos) <= HEALING_RANGE]
            if hurt:
                healer.last_healing = now
                Effect('aura', healer.rect.center, self.visible_sprites)
            for enemy in hurt:
                share = HEALING_SHARE * (0.25 if enemy.boss else 1)
                enemy.health = min(enemy.stats['health'], enemy.health + round(enemy.stats['health'] * share))
                FloatingNumber('+', '#9dff7a', enemy.rect.midtop, self.number_sprites)

    def storm(self):
        now = gameclock.now()
        if self.rain and now >= self.next_strike:
            self.next_strike = now + randint(*STORM_GAP)
            place = self.player.pos + pygame.math.Vector2(uniform(0, STORM_SPREAD), 0).rotate(uniform(0, 360))
            self.hazards.append(Hazard(place, STORM_RADIUS, STORM_WARNING, STORM_DAMAGE, STORM_MONSTER_DAMAGE, 'lightning', 'thunder'))

    def answer_calls(self):
        for caller in [enemy for enemy in self.enemy_sprites if enemy.calling]:
            caller.calling = False
            heard = [other for other in self.enemy_sprites if other.name == caller.name and not other.alert
                     and caller.pos.distance_to(other.pos) <= caller.stats['calls']
                     and other.pos.distance_to(self.player.pos) <= other.stats['notice_radius'] * LOSE_INTEREST]
            # those who are called do not call in turn, or the whole map would come
            for enemy in heard:
                enemy.alert = True
            if heard:
                for enemy in (caller, *heard):
                    FloatingNumber('!', '#ffd75e', enemy.rect.midtop, self.number_sprites)

    def show_who_gave_up(self):
        for enemy in self.enemy_sprites:
            if enemy.lost_track:
                enemy.lost_track = False
                FloatingNumber('?', '#dcebff', enemy.rect.midtop, self.number_sprites)

    def send_the_last(self):
        helpers = self.boss.helpers if self.boss else () # there are always more of those
        if self.hunt or sum(enemy not in helpers for enemy in self.enemy_sprites) > HUNTERS:
            return
        self.hunt = True
        self.hunt_frames = ANNOUNCE_FRAMES
        self.navigator.search_everywhere()
        for enemy in self.enemy_sprites:
            enemy.hunting = True

    def bring_helpers(self):
        boss = self.boss
        if not (boss and boss.alive() and boss.wants_helpers()):
            return
        boss.last_call = gameclock.now()
        boss.tire()
        wanted = min(FURIOUS_HELPERS if boss.furious() else HELPERS, boss.most_helpers() - len(boss.helpers))
        way = pygame.math.Vector2(110, 0)
        for turn in (0, 180, 90, 270, 45, 225, 135, 315):
            if wanted == 0:
                break
            place = boss.pos + way.rotate(turn)
            body = pygame.Rect((0, 0), MONSTER_BODY)
            body.center = place
            if self.obstacle_sprites.touching(body) or not self.navigator.clear_line(boss.pos, place, MONSTER_BODY):
                continue
            helper = self.add_enemy(boss.name, place - (TILESIZE // 2, TILESIZE // 2))
            helper.stats.update(score = 0, drop = 0, shield_drop = 0)
            helper.alert = True
            helper.hunting = self.hunt
            boss.helpers.append(helper)
            Effect('smoke', helper.rect.center, self.visible_sprites)
            wanted -= 1

    def spit_ink(self):
        boss = self.boss
        if not (boss and boss.alive() and boss.wants_ink()):
            return
        boss.last_ink = gameclock.now()
        boss.tire()
        others = INK_SPOTS - 1 + (2 if boss.furious() else 0)
        turn = uniform(0, 360)
        around = [pygame.math.Vector2(INK_SPREAD, 0).rotate(turn + 360 * i / others) for i in range(others)]
        for shift in (pygame.math.Vector2(), *around):
            self.hazards.append(Hazard(self.player.pos + shift, INK_RADIUS, INK_WARNING, round(boss.stats['damage'] * INK_DAMAGE), 0, boss.title(), 'smoke2'))

    def separate_enemies(self):
        enemies = self.enemy_sprites.sprites()
        for i, a in enumerate(enemies):
            for b in enemies[i + 1:]:
                wanted = (a.stats['size'] + b.stats['size']) / 2
                if abs(b.hitbox.centerx - a.hitbox.centerx) >= wanted:
                    continue # most are far apart, and this is quick to see
                gap = pygame.math.Vector2(b.hitbox.center) - a.hitbox.center
                distance = gap.length()
                if distance >= wanted:
                    continue
                if distance == 0:
                    gap.update(1, 0)
                # each moves half of the overlap, a few pixels per frame so it looks smooth
                gap.scale_to_length(min((wanted - distance) / 2, 3))
                a.shove(-gap)
                b.shove(gap)

    def news(self):
        """What is special about this round, as lines of text."""
        news = []
        if self.night:
            news.append('It is night - monsters see less, and some are asleep')
        if self.fog:
            news.append('There is fog - monsters only notice you from nearby')
        if self.rain:
            news.append('It is raining - fire flies less far but thunder reaches further')
        if self.boss:
            news.append(f'A giant {self.boss.name} is waiting')
        if self.bounty:
            news.append(f'Bounty: {round(BOUNTY_SCORE * self.reward)} points if you defeat the marked {self.bounty.name} first')
        news = news or [f'Defeat all {len(self.enemy_sprites)} monsters']
        if self.challenge and self.series:
            news.append(f"{self.series} {'challenge' if self.series == 1 else 'challenges'} met in a row - the next is worth {self.challenge_bonus()} points")
        return news + ([self.challenge.describe()] if self.challenge else [])

    def hint(self):
        """The most useful move the player has not tried yet, as text, or None. Only in the first round."""
        if self.round_number > 1 or not options.on('hints'):
            return None
        player = self.player
        me = pygame.math.Vector2(player.hitbox.center)
        near = [enemy for enemy in self.enemy_sprites if enemy.alert and me.distance_to(enemy.pos) < HINT_DISTANCE]
        for move, useful, text in (
                ('heal', player.health <= player.max_health / 2 and player.ready()['Heal'], 'heals'),
                ('dodge', any(enemy.winding_up or enemy.preparing_charge for enemy in near), 'dodges - monsters glow red before they strike'),
                ('attack', near, 'attacks'),
                ('fire', near and player.ready()['Fire'], 'throws a fireball'),
                ('thunder', len(near) > 1 and player.ready()['Thunder'], 'strikes every monster around you'),
                ('frost', len(near) > 1 and player.ready()['Frost'], 'slows every monster around you'),
                ('move', True, 'to move')):
            if useful and move not in player.tried:
                return f'{controls.name_for(move)} {text}'
        return None

    def hidden_target(self):
        """The nearest monster, but only when none can be seen on screen."""
        view = self.display_surface.get_rect(topleft = self.visible_sprites.offset)
        if any(view.colliderect(enemy.hitbox) for enemy in self.enemy_sprites):
            return None
        me = pygame.math.Vector2(self.player.hitbox.center)
        return min(self.enemy_sprites, key = lambda enemy: me.distance_to(enemy.hitbox.center), default = None)

    def points_to_spring(self):
        view = self.display_surface.get_rect(topleft = self.visible_sprites.offset)
        return self.spring.full and 0 < self.player.health <= self.player.max_health * LOW_HEALTH and not view.colliderect(self.spring.rect)

    def draw(self):
        self.visible_sprites.custom_draw(self.player)
        for hazard in self.hazards:
            self.ui.danger(hazard.pos - self.visible_sprites.offset, hazard.radius, hazard.share())
        if self.evening:
            self.ui.evening()
        if self.night:
            burning = [*self.player.spell_sprites, *self.flame_sprites, *self.grass_fires, *(enemy for enemy in self.enemy_sprites if enemy.burns_left)]
            self.ui.night(self.player.rect.center - self.visible_sprites.offset, [one.rect.center - self.visible_sprites.offset for one in burning])
        if self.fog:
            self.ui.fog(self.player.rect.center - self.visible_sprites.offset)
        if self.rain:
            self.ui.rain()
        if self.player.shield:
            self.ui.shield_ring(self.player.rect.center - self.visible_sprites.offset)
        if self.blessing > 1:
            self.ui.blessing_mark(self.player.rect.midtop - self.visible_sprites.offset)
        side = self.player.hurt_side()
        if side:
            self.ui.hurt_arc(self.player.rect.center - self.visible_sprites.offset, *side)
        target = self.hidden_target()
        if target:
            offset = self.visible_sprites.offset
            kind = 'boss' if target.boss else 'golden' if target.golden else 'special' if target.variant else 'monster'
            self.ui.arrow(self.player.rect.center - offset, target.hitbox.center - offset, MAP_COLOURS[kind])
        if self.points_to_spring():
            offset = self.visible_sprites.offset
            self.ui.arrow(self.player.rect.center - offset, self.spring.rect.center - offset, MAP_COLOURS['spring'], 118)
        if self.bounty:
            offset = self.visible_sprites.offset
            if self.display_surface.get_rect(topleft = offset).colliderect(self.bounty.rect):
                self.ui.bounty_mark(self.bounty.rect.midtop - offset)
            else:
                self.ui.arrow(self.player.rect.center - offset, self.bounty.hitbox.center - offset, BOUNTY_COLOUR, 146)
        for enemy in self.enemy_sprites:
            if enemy.winding_up or enemy.preparing_charge:
                self.ui.warning_mark(enemy.rect.midtop - self.visible_sprites.offset)
            if enemy.asleep:
                self.ui.sleep_mark(enemy.rect.midtop - self.visible_sprites.offset)
            if enemy.stunned():
                self.ui.stun_stars(enemy.rect.midtop - self.visible_sprites.offset)
            if enemy.health < enemy.stats['health'] and not enemy.boss:
                self.ui.monster_bar(enemy, self.visible_sprites.offset)
        for number in self.number_sprites:
            self.display_surface.blit(number.image, number.rect.topleft - self.visible_sprites.offset)
        if self.map.shown:
            self.map.draw(self.display_surface, self)
        if self.boss and self.boss.alive() and self.boss.alert:
            self.ui.boss_bar(self.boss)
        self.ui.draw(self.player, self.score, len(self.enemy_sprites), self.round_number, self.combo_factor(), self.difficulty, self.combo_left(),
                     self.challenge.progress() if self.challenge else None, record = 0 < self.best_before < self.score,
                     clock = self.play_time if options.on('clock') else None)

    def run(self):
        #update and draw game
        self.draw()
        if self.fade_frames:
            self.ui.fade(self.fade_frames / FADE_FRAMES)
            self.fade_frames -= 1

        if self.lost():
            # freeze the world and show the message
            if not self.death_played:
                self.death_played = True
                self.death_sound.play()
            self.ui.banner('YOU DIED', *self.finish(), f"Press {controls.prompt('Enter', 'Start')} to try again",
                f"Press {controls.prompt('T', 'Back')} for the title screen")
            return

        self.navigator.update(self.player.hitbox.center)
        if self.won():
            self.won_frames += 1
            if not self.offers:
                self.offers = sample(self.open_upgrades(), UPGRADES_OFFERED)
                self.finish()
                self.keep_win()
            self.player.end_attack()
            self.hazards.clear()
            for spell in [*self.player.spell_sprites, *self.flame_sprites]:
                spell.kill()
            # let the last death effect finish behind the message
            for sprite in self.visible_sprites:
                if isinstance(sprite, (Effect, Ghost)):
                    sprite.update()
            self.number_sprites.update()
            ahead = preview(self.round_number + 1)
            choices = (f'Choose an upgrade for round {self.round_number + 1}' + (f' ({ahead})' if ahead else ''),
                *(f'{key}: {self.describe_offer(name)}' for key, name in enumerate(self.offers, 1)),
                *([f"Press {controls.prompt('4', 'Y')} to see three others {f'for {self.swap_cost()} points' if self.swap_cost() else 'for free'}"] if self.can_swap() else []),
                *(['On a controller: X, A or B'] if controls.connected() else []))
            self.ui.banner(f'VICTORY - GRADE {self.grade()}', *self.finish(), *(choices if self.can_upgrade() else ()))
            return

        if self.announce_frames:
            self.ui.announce(f'ROUND {self.round_number}', self.news(),
                             min(1, self.announce_frames * 2 / ANNOUNCE_FRAMES))
            self.announce_frames -= 1
        if self.hunt_frames:
            self.ui.announce('', ['The last monsters are coming for you'], min(1, self.hunt_frames * 2 / ANNOUNCE_FRAMES))
            self.hunt_frames -= 1
        if self.boss and self.boss.alert and self.boss_frames is None:
            self.boss_frames = ANNOUNCE_FRAMES
        if self.boss_frames:
            if not self.announce_frames and not self.hunt_frames: # one message at a time
                self.ui.announce('', [f'The giant {self.boss.name} has seen you'], min(1, self.boss_frames * 2 / ANNOUNCE_FRAMES))
            self.boss_frames -= 1
        if self.goal_frames and not (self.announce_frames or self.hunt_frames or self.boss_frames):
            self.ui.announce('', self.goal_lines, min(1, self.goal_frames * 2 / ANNOUNCE_FRAMES))
            self.goal_frames -= 1
        hint = self.hint() or self.shrine_hint()
        if hint:
            self.ui.hint(hint)
        self.play_time += 1 / FPS
        self.look_at_goals()
        health = self.player.health
        self.send_the_last()
        self.guard_healers()
        self.send_for_help()
        for enemy in self.enemy_sprites:
            enemy.think(self.player, self.navigator)
        self.answer_calls()
        self.show_who_gave_up()
        self.bring_helpers()
        self.spit_ink()
        self.visible_sprites.update()
        self.number_sprites.update()
        self.separate_enemies()
        self.player_attack()
        self.hit_again()
        if self.player.weapon:
            self.cut_grass(self.player.weapon.swing)
        self.return_flames()
        self.visit_shrine()
        self.strike_barrels() # before the spells that hit them are gone
        self.spell_hits()
        self.burn_enemies()
        self.burn_grass()
        self.slam_enemies()
        self.thorn_hits()
        self.dodge_hits()
        self.trample()
        self.thunder_hits()
        self.frost_hits()
        self.flame_hits()
        self.storm()
        self.heal_monsters()
        self.hazards.update(self)
        self.lowest_health = min(self.lowest_health, self.player.health / self.player.max_health)
        if self.player.health < health:
            if options.on('numbers'):
                FloatingNumber(health - self.player.health, '#ff5c57', self.player.hitbox.midtop, self.number_sprites)
            if options.on('shake'):
                self.visible_sprites.shake = SHAKE_FRAMES
                controls.rumble(0.6, 200)
        self.collect_pickups()
        self.visit_spring()
        self.visit_chest()
        if self.player.health > health and options.on('numbers'):
            FloatingNumber(f'+{self.player.health - health}', '#6fe36f', self.player.hitbox.midtop, self.number_sprites)
