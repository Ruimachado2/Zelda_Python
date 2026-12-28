import pygame
from collections import deque
from random import randint, uniform
import gameclock
import options
import sound
from settings import *
from entity import Entity
from support import import_folder, tinted
from particles import Effect
from magic import MonsterFlame

class Enemy(Entity):
    outlined = True # if the player has switched that on

    def __init__(self, name, pos, groups, obstacle_sprites, flame_sprites, toughness = 1, strength = 1, boss = False, golden = False):
        super().__init__(groups, obstacle_sprites)
        self.name = name
        self.flame_sprites = flame_sprites
        self.stats = dict(MONSTERS[name])
        self.stats['health'] = round(self.stats['health'] * toughness)
        self.stats['damage'] = round(self.stats['damage'] * strength)
        self.boss = boss
        self.golden = golden
        self.away = 0 # px from the player
        self.next_sparkle = 0
        self.asleep = False
        self.variant = None # the name of its special power
        if golden:
            self.stats['health'] *= GOLDEN_HEALTH
            self.stats['score'] *= GOLDEN_SCORE
        if boss:
            boss_health, boss_size, boss_damage = BOSSES[name]
            for stat, factor in (('health', boss_health), ('damage', boss_damage), ('score', BOSS_SCORE),
                                 ('size', boss_size), ('attack_radius', BOSS_REACH)):
                self.stats[stat] = round(self.stats[stat] * factor)
            self.stats['knockback'] *= BOSS_KNOCKBACK
        self.animations = {
            status: import_folder(f'./graphics/monsters/{name}/{status}')
            for status in ('idle', 'move', 'attack')
        }
        if boss:
            self.animations = {status: [pygame.transform.scale_by(frame, boss_size) for frame in frames]
                               for status, frames in self.animations.items()}
        if golden:
            self.animations = {status: [tinted(frame, GOLDEN_TINT) for frame in frames] for status, frames in self.animations.items()}
        self.health = self.stats['health']
        self.hit_time = None
        self.recent_hits = deque(maxlen = 6) # the swings and spells that hit it last
        self.burns_left = 0 # how often fire will still hurt it
        self.next_burn = 0
        self.fire_reach = 1 # less in the rain
        self.alert = False # has it noticed the player?
        self.lost_track = False # has it just given up, and not yet shown it?
        self.last_hurt = -HURT_MEMORY # when something last hit it
        self.hunting = False # one of the last, which come from anywhere
        self.helpers = [] # brought by a boss
        self.last_call = 0 # when it last brought some
        self.last_ink = 0 # when a giant squid last spat some
        self.calling = False # has it just seen the player, and not yet called others?
        self.last_attack = -self.stats['cooldown'] # ready straight away
        self.winding_up = False
        self.charge_start = -CHARGE_COOLDOWN # when the last charge began its warning
        self.charge_way = None # direction of the charge, once running
        self.last_run = -CHARGE_COOLDOWN # when it last began to run
        self.preparing_charge = False
        self.gait = 1 # how fast it walks at the moment, times its normal speed
        self.side = 1 if pos[0] // TILESIZE % 2 else -1 # which way round the player it steps
        self.last_effort = -BOSS_REST # when a boss last finished a big attack
        self.volleys = 0 # how often it has thrown flames
        self.stunned_until = 0
        self.chilled_until = 0
        self.scared_until = 0
        self.last_healing = -HEALING_GAP # when it last healed others
        self.fleeing_to = None # the monster it runs to for help
        self.fled = False # it does so only once
        self.guarded = False # does another monster fight nearby, so that a healing one can stay behind?
        self.knockback = pygame.math.Vector2()
        self.slammed = False # has it just been knocked into something?
        self.last_slam = -WALL_GAP
        self.hit_sound = sound.load('./audio/hit.wav')
        self.death_sound = sound.load('./audio/death.wav')
        self.attack_sound = sound.load(f'./audio/attack/{ATTACK_SOUNDS[name]}.wav')
        self.status = 'idle'
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(center = (pos[0] + TILESIZE // 2, pos[1] + TILESIZE // 2))
        self.cast_shadow()
        # a body smaller than a tile, so every monster fits through one-tile gaps
        self.hitbox = pygame.Rect((0, 0), MONSTER_BODY)
        self.hitbox.center = self.rect.center
        self.pos = pygame.math.Vector2(self.hitbox.center)
        self.home = self.pos.copy() # it strolls around here
        self.stroll_to = None
        self.next_stroll = gameclock.now() + randint(0, WANDER_REST[1])

    def become_special(self):
        self.variant, _, added, taken = VARIANTS[self.name]
        self.animations = {status: [tinted(frame, added, taken) for frame in frames] for status, frames in self.animations.items()}
        self.image = self.animations[self.status][0]

    def title(self):
        """What to call it, such as 'a giant raccoon'."""
        kind = 'giant' if self.boss else 'golden' if self.golden else self.variant
        words = f'{kind} {self.name}' if kind else self.name
        return f"{'an' if words[0] in 'aeiou' else 'a'} {words}"

    def hurt(self, player):
        """Hit the player. Returns False if they dodged or were safe."""
        if not player.take_damage(self.stats['damage']):
            return False
        player.remember_hit(self.title(), self.pos)
        player.attackers.append(self)
        return True

    def take_damage(self, amount, swing, source, push = 1):
        # a swing touches the monster for many frames but only counts once
        if swing in self.recent_hits:
            return 0
        self.recent_hits.append(swing)
        self.alert = True
        self.hit_time = self.last_hurt = gameclock.now()
        sound.play_at(self.hit_sound, self.away)
        self.health -= amount

        # get pushed away from whoever hit us
        away = pygame.math.Vector2(self.hitbox.center) - source
        if away.magnitude() != 0 and push:
            self.knockback = away.normalize() * self.stats['knockback'] * push
        if self.health <= 0:
            sound.play_at(self.death_sound, self.away)
            Effect(DEATH_EFFECTS[self.name], self.hitbox.center, self.groups()[0], 0.15)
            self.kill()
            return self.stats['score']
        return 0

    def ignite(self):
        self.burns_left = BURN_TIMES
        self.next_burn = gameclock.now() + BURN_GAP

    def burns_now(self):
        """Does the fire hurt it at this moment? Counts it if so."""
        if not self.burns_left or gameclock.now() < self.next_burn:
            return False
        self.burns_left -= 1
        self.next_burn += BURN_GAP
        return True

    def interrupt(self):
        """Break off an attack that is being prepared. A boss does not let itself be stopped."""
        if self.boss or not (self.winding_up or self.preparing_charge):
            return False
        self.winding_up = self.preparing_charge = False
        self.last_attack = gameclock.now()
        return True

    def stun(self, duration):
        """A boss is not stunned by a blow, only by running into something."""
        if not self.boss:
            self.interrupt()
            self.charge_way = None
            self.stunned_until = max(self.stunned_until, gameclock.now() + duration) # never shorter than it was

    def stunned(self):
        return gameclock.now() < self.stunned_until

    def scare(self):
        """Run from the player for a moment. Raccoons and bosses are too big for that."""
        if self.boss or self.stats.get('charges') or not self.alert:
            return False
        self.interrupt()
        self.scared_until = gameclock.now() + SCARE_TIME
        return True

    def scared(self):
        return gameclock.now() < self.scared_until

    def tire(self):
        """A boss stands still for a moment after a big attack, which gives the player an opening."""
        if self.boss:
            self.last_effort = gameclock.now()
            Effect('smoke', self.rect.midtop, self.groups()[0]) # its breath

    def resting(self):
        return self.boss and (gameclock.now() - self.last_effort) * self.pace() < BOSS_REST

    def chill(self):
        self.chilled_until = gameclock.now() + FROST_TIME * (0.5 if self.boss else 1)

    def chilled(self):
        return gameclock.now() < self.chilled_until

    def furious(self):
        return self.boss and self.health <= self.stats['health'] * FURIOUS_HEALTH

    def pace(self):
        """How fast it moves and recovers, compared with normal."""
        angry = self.stats.get('angers') and self.health <= self.stats['health'] * ANGRY_HEALTH
        pace = FURIOUS_PACE if self.furious() else ANGRY_SPEED if angry else 1
        return pace * (FROST_PACE if self.chilled() else 1)

    def wants_helpers(self):
        if not (self.boss and self.alert and 'calls' in self.stats):
            return False
        self.helpers = [helper for helper in self.helpers if helper.alive()]
        return len(self.helpers) < self.most_helpers() and gameclock.now() - self.last_call >= HELPERS_COOLDOWN

    def wants_ink(self):
        return (self.boss and self.alert and self.name == 'squid' and self.away <= INK_RANGE
                and (gameclock.now() - self.last_ink) * self.pace() >= INK_GAP)

    def most_helpers(self):
        return HELPERS_LIMIT + (FURIOUS_HELPERS - HELPERS if self.furious() else 0)

    def in_reach(self, player, navigator, distance, reach = 1):
        width = FLAME_BODY if self.stats.get('throws') else (2, 2)
        return (distance <= self.stats['attack_radius'] * reach
                and navigator.clear_line(self.hitbox.center, player.hitbox.center, width))

    def backing_off(self, distance):
        waiting = (gameclock.now() - self.last_attack) * self.pace() < self.stats['cooldown'] # as in attack
        return waiting and distance < self.stats.get('keeps_away', 0)

    def wants_help(self):
        return ('calls' in self.stats and self.alert and not (self.boss or self.fled or self.hunting or self.stunned())
                and self.health <= self.stats['health'] * FLEE_HEALTH)

    def flee_to(self, friend):
        self.fled = True
        self.fleeing_to = friend
        self.flee_end = gameclock.now() + FLEE_TIME

    def flee(self):
        """Run to the other, and call it once there."""
        gap = self.fleeing_to.pos - self.pos
        arrived = gap.magnitude() <= self.stats['size'] * 1.5
        if arrived or not self.fleeing_to.alive() or gameclock.now() > self.flee_end:
            self.calling = arrived
            self.fleeing_to = None
            return
        self.status = 'move'
        self.gait = FLEE_PACE
        self.direction.update(gap)

    def has_room(self, way, navigator):
        """Can it take a step this way?"""
        if not way.magnitude():
            return False
        middle = pygame.math.Vector2(self.hitbox.center)
        return navigator.clear_line(middle, middle + way.normalize() * SIDESTEP_ROOM, self.hitbox.size)

    def back_away(self, to_player, navigator):
        """Walk away from the player, or along whatever is in the way."""
        self.status = 'move'
        ways = [(-to_player).rotate(turn * self.side) for turn in (0, 45, -45, 90, -90)]
        self.direction.update(next((way for way in ways if self.has_room(way, navigator)), ways[0]))

    def sidestep(self, to_player, navigator):
        """Walk around the player, and turn round where there is no room."""
        for side in (self.side, -self.side):
            way = to_player.rotate(90 * side)
            if self.has_room(way, navigator):
                self.side = side
                self.gait = SIDESTEP_PACE
                self.status = 'move'
                self.direction.update(way)
                return

    def my_turn(self):
        return not self.stats.get('throws') or self.boss or gameclock.now() - self.flame_sprites.last_throw >= THROW_GAP

    def attack(self):
        now = gameclock.now()
        # a monster being knocked back cannot start an attack
        if (now - self.last_attack) * self.pace() >= self.stats['cooldown'] and self.knockback.magnitude() <= 1 and self.my_turn():
            self.last_attack = now
            if self.stats.get('throws'):
                self.flame_sprites.last_throw = now
            self.winding_up = True
        posing = now - self.last_attack < self.stats['windup'] + ATTACK_POSE_TIME
        self.status = 'attack' if posing else 'idle'

    def ring_next(self):
        """Is its next throw a ring of flames all around?"""
        return self.boss and self.stats.get('throws') and self.volleys % RING_EVERY == RING_EVERY - 1

    def volley(self):
        """The directions of the flames it throws at once, in degrees from the player."""
        if self.ring_next():
            return [RING_GAP + i * (360 - 2 * RING_GAP) / (RING_FLAMES - 1) for i in range(RING_FLAMES)]
        return FURIOUS_FLAMES if self.furious() else BOSS_FLAMES if self.boss else (0,)

    def strike(self, player, navigator, distance):
        self.winding_up = False
        if self.stats.get('throws'):
            sound.play_at(self.attack_sound, distance)
            for turn in self.volley():
                MonsterFlame(self, player.hitbox.center, [self.groups()[0], self.flame_sprites], turn)
            self.volleys += 1
            self.tire()
            return
        # the player may have moved away or behind something during the wind-up
        if self.in_reach(player, navigator, distance, STRIKE_REACH) and self.hurt(player):
            self.attack_sound.play()
            Effect(ATTACK_EFFECTS[self.name], player.rect.center, self.groups()[0])

    def notice(self, player, navigator, distance):
        if self.hunting:
            self.alert = True
        elif self.alert:
            # keeps chasing round corners until the player gets well away
            self.alert = distance <= self.stats['notice_radius'] * LOSE_INTEREST or gameclock.now() - self.last_hurt < HURT_MEMORY
            self.lost_track = not self.alert
        elif distance <= self.stats['notice_radius']:
            if navigator.clear_line(self.hitbox.center, player.hitbox.center, (2, 2)):
                self.see()
        return self.alert

    def see(self):
        if not self.alert:
            self.alert = True
            self.calling = 'calls' in self.stats

    def can_charge(self, player, navigator, distance):
        nearest, furthest = CHARGE_DISTANCE
        cooldown = FURIOUS_CHARGE_COOLDOWN if self.furious() else BOSS_CHARGE_COOLDOWN if self.boss else CHARGE_COOLDOWN
        return (self.stats.get('charges') and self.alert and not self.winding_up and nearest <= distance <= furthest
                and (gameclock.now() - self.charge_start) * self.pace() >= cooldown
                and self.knockback.magnitude() <= 1
                and navigator.clear_line(self.hitbox.center, player.hitbox.center, self.hitbox.size))

    def prepare_charge(self, to_player):
        self.status = 'attack'
        if gameclock.now() - self.charge_start >= CHARGE_WINDUP:
            self.preparing_charge = False
            self.last_run = gameclock.now()
            self.charge_way = to_player.normalize() if to_player.magnitude() else pygame.math.Vector2(0, 1)
            self.direction.update(self.charge_way)
            self.attack_sound.play()

    def charge(self, player):
        self.status = 'move'
        self.direction.update(self.charge_way)
        if self.hitbox.inflate(CHARGE_WIDTH, CHARGE_WIDTH).colliderect(player.hitbox) and self.hurt(player):
            Effect(ATTACK_EFFECTS[self.name], player.rect.center, self.groups()[0])
        if gameclock.now() - self.charge_start >= CHARGE_WINDUP + CHARGE_TIME:
            self.charge_way = None
            self.tire()

    def wander(self):
        """Take a short walk now and then."""
        now = gameclock.now()
        if self.stroll_to and (now > self.stroll_end or self.pos.distance_to(self.stroll_to) < 4):
            self.stroll_to = None
            self.next_stroll = now + randint(*WANDER_REST)
        elif not self.stroll_to and now >= self.next_stroll:
            if self.pos.distance_to(self.home) > WANDER_RANGE * 1.5:
                self.home = self.pos.copy() # it chased the player here, and stays
            self.stroll_to = self.home + pygame.math.Vector2(uniform(20, WANDER_RANGE), 0).rotate(uniform(0, 360))
            self.stroll_end = now + WANDER_TIME
        self.status = 'move' if self.stroll_to else 'idle'
        if self.stroll_to:
            self.direction.update(self.stroll_to - self.pos)

    def think(self, player, navigator):
        to_player = pygame.math.Vector2(player.hitbox.center) - self.hitbox.center
        distance = self.away = to_player.magnitude()
        self.direction.update(0, 0)
        self.gait = 1

        if self.asleep and (self.alert or self.hunting or distance <= SLEEP_HEARING):
            self.asleep = False
        if self.stunned() or self.asleep:
            self.status = 'idle'
        elif self.scared():
            self.back_away(to_player, navigator)
        elif self.preparing_charge:
            self.prepare_charge(to_player)
        elif self.charge_way:
            self.charge(player)
        elif self.resting() and not self.winding_up:
            self.status = 'idle'
        elif self.can_charge(player, navigator, distance):
            self.charge_start = gameclock.now()
            self.preparing_charge = True
            self.status = 'attack'
        elif self.winding_up:
            self.status = 'attack'
            if gameclock.now() - self.last_attack >= self.stats['windup']:
                self.strike(player, navigator, distance)
        elif self.fleeing_to:
            self.flee()
        elif self.backing_off(distance):
            self.back_away(to_player, navigator)
        elif self.guarded and self.alert and distance < HEALER_DISTANCE:
            self.back_away(to_player, navigator)
        elif self.guarded and self.alert and distance < HEALER_DISTANCE + SIDESTEP_ROOM:
            self.status = 'idle' # near enough to help
        elif self.in_reach(player, navigator, distance):
            self.see()
            self.attack()
            if self.stats.get('throws') and self.status == 'idle':
                self.sidestep(to_player, navigator)
        elif self.notice(player, navigator, distance):
            self.status = 'move'
            waypoint = navigator.next_point(self.hitbox, player.hitbox.center)
            self.direction.update(pygame.math.Vector2(waypoint) - self.hitbox.center)
        else:
            self.wander()

    def sparkle(self):
        now = gameclock.now()
        if self.golden and now >= self.next_sparkle:
            self.next_sparkle = now + GOLDEN_SPARKLE
            turn = now % 360 # somewhere else each time
            Effect('sparkle', self.hitbox.center + pygame.math.Vector2(self.stats['size'] / 2, 0).rotate(turn), self.groups()[0])

    def update(self):
        self.sparkle()
        if self.charge_way:
            # nothing pushes a charging monster aside; only scenery stops it
            self.knockback.update(0, 0)
            before = self.pos.copy()
            speed = CHARGE_SPEED * (FROST_PACE if self.chilled() else 1)
            self.move(speed)
            # sliding along a wall does not count as getting ahead
            if (self.pos - before).dot(self.charge_way) < speed * CHARGE_BLOCKED:
                self.charge_way = None
                self.stunned_until = gameclock.now() + STUN_TIME
                Effect('smoke2', self.hitbox.center, self.groups()[0])
        elif self.knockback.magnitude() > 1:
            # being pushed overrides walking
            self.direction.update(self.knockback)
            before = self.pos.copy()
            self.move(self.knockback.magnitude())
            now = gameclock.now()
            if (self.knockback.magnitude() >= WALL_SPEED and self.pos.distance_to(before) < self.knockback.magnitude() / 2
                    and now - self.last_slam >= WALL_GAP):
                self.slammed = True
                self.last_slam = now
            self.knockback *= 0.8
        elif self.direction.magnitude() != 0:
            self.move(self.stats['speed'] * self.pace() * self.gait * (1 if self.alert else WANDER_PACE))
        self.animate_frames(self.animations[self.status])
        self.shape = self.image # shared, unlike the coloured or pale copies below, so its outline is drawn only once

        if self.chilled():
            self.image = self.image.copy()
            self.image.fill(FROST_TINT, special_flags = pygame.BLEND_RGB_ADD)
        if self.winding_up or self.preparing_charge:
            # glow red as a warning
            self.image = self.image.copy()
            self.image.fill(RING_GLOW if self.ring_next() else (110, 0, 0), special_flags = pygame.BLEND_RGB_ADD)

        if self.hit_time is not None:
            # flicker, without changing the shared animation frame
            now = gameclock.now()
            self.image = self.image.copy()
            self.image.set_alpha(150 if not options.on('flashing') else 80 if (now // 60) % 2 else 255)
            if now - self.hit_time >= HIT_TIME:
                self.hit_time = None
