import pygame
import gameclock
from settings import *
from entity import Entity
from support import import_folder
from particles import Effect
from magic import MonsterFlame

class Enemy(Entity):
    def __init__(self, name, pos, groups, obstacle_sprites, flame_sprites, strength = 1):
        super().__init__(groups, obstacle_sprites)
        self.name = name
        self.flame_sprites = flame_sprites
        self.stats = dict(MONSTERS[name])
        self.stats['health'] = round(self.stats['health'] * strength)
        self.stats['damage'] = round(self.stats['damage'] * strength)
        self.animations = {
            status: import_folder(f'./graphics/monsters/{name}/{status}')
            for status in ('idle', 'move', 'attack')
        }
        self.health = self.stats['health']
        self.hit_time = None
        self.last_swing = None
        self.alert = False # has it noticed the player?
        self.last_attack = -self.stats['cooldown'] # ready straight away
        self.winding_up = False
        self.knockback = pygame.math.Vector2()
        self.hit_sound = pygame.mixer.Sound('./audio/hit.wav')
        self.death_sound = pygame.mixer.Sound('./audio/death.wav')
        self.attack_sound = pygame.mixer.Sound(f'./audio/attack/{ATTACK_SOUNDS[name]}.wav')
        self.attack_sound.set_volume(0.3)
        self.hit_sound.set_volume(0.3)
        self.death_sound.set_volume(0.3)
        self.status = 'idle'
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(center = (pos[0] + TILESIZE // 2, pos[1] + TILESIZE // 2))
        # a body smaller than a tile, so every monster fits through one-tile gaps
        self.hitbox = pygame.Rect((0, 0), MONSTER_BODY)
        self.hitbox.center = self.rect.center
        self.pos = pygame.math.Vector2(self.hitbox.center)

    def take_damage(self, amount, swing, source):
        # a swing touches the monster for many frames but only counts once
        if swing == self.last_swing:
            return 0
        self.last_swing = swing
        self.alert = True
        self.hit_time = gameclock.now()
        self.hit_sound.play()
        self.health -= amount

        # get pushed away from whoever hit us
        away = pygame.math.Vector2(self.hitbox.center) - source
        if away.magnitude() != 0:
            self.knockback = away.normalize() * self.stats['knockback']
        if self.health <= 0:
            self.death_sound.play()
            Effect(DEATH_EFFECTS[self.name], self.hitbox.center, self.groups()[0], 0.15)
            self.kill()
            return self.stats['score']
        return 0

    def in_reach(self, player, navigator, distance, reach = 1):
        width = FLAME_BODY if self.stats.get('throws') else (2, 2)
        return (distance <= self.stats['attack_radius'] * reach
                and navigator.clear_line(self.hitbox.center, player.hitbox.center, width))

    def attack(self):
        now = gameclock.now()
        # a monster being knocked back cannot start an attack
        if now - self.last_attack >= self.stats['cooldown'] and self.knockback.magnitude() <= 1:
            self.last_attack = now
            self.winding_up = True
        posing = now - self.last_attack < self.stats['windup'] + ATTACK_POSE_TIME
        self.status = 'attack' if posing else 'idle'

    def strike(self, player, navigator, distance):
        self.winding_up = False
        if self.stats.get('throws'):
            self.attack_sound.play()
            MonsterFlame(self, player.hitbox.center, [self.groups()[0], self.flame_sprites])
            return
        # the player may have moved away or behind something during the wind-up
        if self.in_reach(player, navigator, distance, STRIKE_REACH) and player.take_damage(self.stats['damage']):
            self.attack_sound.play()
            Effect(ATTACK_EFFECTS[self.name], player.rect.center, self.groups()[0])

    def notice(self, player, navigator, distance):
        if self.alert:
            # keeps chasing round corners until the player gets well away
            self.alert = distance <= self.stats['notice_radius'] * LOSE_INTEREST
        elif distance <= self.stats['notice_radius']:
            self.alert = navigator.clear_line(self.hitbox.center, player.hitbox.center, (2, 2))
        return self.alert

    def think(self, player, navigator):
        to_player = pygame.math.Vector2(player.hitbox.center) - self.hitbox.center
        distance = to_player.magnitude()
        self.direction.update(0, 0)

        if self.winding_up:
            self.status = 'attack'
            if gameclock.now() - self.last_attack >= self.stats['windup']:
                self.strike(player, navigator, distance)
        elif self.in_reach(player, navigator, distance):
            self.attack()
        elif self.notice(player, navigator, distance):
            self.status = 'move'
            waypoint = navigator.next_point(self.hitbox, player.hitbox.center)
            self.direction.update(pygame.math.Vector2(waypoint) - self.hitbox.center)
        else:
            self.status = 'idle'

    def update(self):
        if self.knockback.magnitude() > 1:
            # being pushed overrides walking
            self.direction.update(self.knockback)
            self.move(self.knockback.magnitude())
            self.knockback *= 0.8
        elif self.direction.magnitude() != 0:
            self.move(self.stats['speed'])
        self.animate_frames(self.animations[self.status])

        if self.winding_up:
            # glow red as a warning
            self.image = self.image.copy()
            self.image.fill((110, 0, 0), special_flags = pygame.BLEND_RGB_ADD)

        if self.hit_time is not None:
            # flicker, without changing the shared animation frame
            now = gameclock.now()
            self.image = self.image.copy()
            self.image.set_alpha(80 if (now // 60) % 2 else 255)
            if now - self.hit_time >= HIT_TIME:
                self.hit_time = None
