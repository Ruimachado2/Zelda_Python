import pygame
from functools import lru_cache
from settings import *
from particles import frames_for

DIRECTIONS = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}

@lru_cache(maxsize = None)
def icy_frames():
    frames = []
    for frame in frames_for('flame/frames'):
        frame = frame.copy() # the original is shared
        frame.fill((150, 60, 0), special_flags = pygame.BLEND_RGB_SUB)
        frame.fill((0, 60, 190), special_flags = pygame.BLEND_RGB_ADD)
        frames.append(frame)
    return frames

class Flame(pygame.sprite.Sprite):
    """Flies straight ahead until it hits something or burns out."""
    burns = False # does it set monsters on fire?
    pierces = 0 # how many monsters it still goes through

    def __init__(self, start, direction, speed, reach, groups):
        super().__init__(groups)
        self.mark = self # what tells its hits from others
        self.frames = frames_for('flame/frames')
        self.frame_index = 0
        self.direction = pygame.math.Vector2(direction)
        self.speed = speed
        self.reach = reach
        self.travelled = 0
        self.image = self.frames[0]
        self.pos = pygame.math.Vector2(start)
        self.rect = self.image.get_rect(center = self.pos)

    def body(self):
        """The part that scenery stops."""
        return self.rect.inflate(-10, -20)

    def update(self):
        self.pos += self.direction * self.speed
        self.travelled += self.speed
        self.frame_index = (self.frame_index + 0.3) % len(self.frames)
        self.image = self.frames[int(self.frame_index)]
        self.rect = self.image.get_rect(center = self.pos)
        if self.travelled >= self.reach:
            self.kill()

class Fireball(Flame):
    """The player's spell. It flies the way the player walks, also diagonally, or else the way they face."""
    burns = True

    def __init__(self, player, groups):
        direction = pygame.math.Vector2(player.direction if player.direction.magnitude() else DIRECTIONS[player.facing]).normalize()
        super().__init__(player.rect.center + direction * 40, direction, FIREBALL_SPEED, FIREBALL_RANGE * player.fire_reach * player.spell_reach, groups)
        self.damage = FIREBALL_DAMAGE
        self.pierces = player.pierce

@lru_cache(maxsize = None)
def draw_wave(facing):
    image = pygame.Surface((64, 64), pygame.SRCALPHA)
    way = pygame.math.Vector2(DIRECTIONS[facing])
    outer = [way.rotate(turn) * 30 for turn in range(-60, 61, 10)]
    inner = [way.rotate(turn) * 26 - way * 10 for turn in range(60, -61, -10)]
    points = [point - way * 12 + (32, 32) for point in outer + inner]
    pygame.draw.polygon(image, '#ddfffe', points)
    pygame.draw.polygon(image, '#3a7bd5', points, 2)
    return image

class Wave(Flame):
    """Sent out by a sword at full health. It is part of the swing, so no monster is hit by both."""
    def __init__(self, player, groups):
        way = pygame.math.Vector2(DIRECTIONS[player.facing])
        super().__init__(player.rect.center + way * 60, way, WAVE_SPEED, WAVE_RANGE, groups)
        self.damage = WAVE_DAMAGE
        self.mark = player.attack_time
        self.frames = [draw_wave(player.facing)]
        self.image = self.frames[0]

    def body(self):
        body = pygame.Rect((0, 0), WAVE_BODY)
        body.center = self.rect.center
        return body

class ReturnedFlame(Flame):
    """A monster's flame that the player hit back the way it came."""
    def __init__(self, flame, groups):
        super().__init__(flame.pos, -flame.direction, RETURN_SPEED, flame.reach, groups)
        self.damage = RETURN_DAMAGE

class MonsterFlame(Flame):
    """Thrown by a monster at where the player is standing."""
    def __init__(self, enemy, target, groups, turn = 0):
        direction = pygame.math.Vector2(target) - enemy.hitbox.center
        if direction.magnitude() == 0:
            direction.update(0, 1)
        super().__init__(enemy.hitbox.center, direction.normalize().rotate(turn), FLAME_SPEED, FLAME_RANGE * enemy.fire_reach, groups)
        self.damage = enemy.stats['damage']
        self.thrower = enemy.title()
        self.chills = enemy.variant == 'icy'
        if self.chills:
            self.frames = icy_frames()
        self.effect = ATTACK_EFFECTS[enemy.name]

    @property
    def hitbox(self):
        body = pygame.Rect((0, 0), FLAME_BODY)
        body.center = self.rect.center
        return body
