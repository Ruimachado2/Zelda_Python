import pygame
import gameclock
from functools import lru_cache
from settings import *
from support import load_image

class Pickup(pygame.sprite.Sprite):
    """Lies on the ground until the player comes near and can use it."""
    kind = None # its name in MAP_COLOURS
    end = None # when it is gone, if it does not stay

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = self.picture()
        self.rect = self.image.get_rect(center = pos)
        self.hitbox = self.rect.inflate(-24, -24)

    def update(self):
        if self.end is None:
            return
        left = (self.end - gameclock.now()) / STARFALL_STAYS
        if left <= 0:
            self.kill()
        elif left < 0.25:
            self.image = self.picture().copy() # the original is shared
            self.image.set_alpha(round(255 * left * 4))

    def needed(self, player):
        """Would it do anything now?"""
        return True

    def wanted(self, player):
        """Would nothing of it be wasted? Then it comes by itself."""
        raise NotImplementedError

    def give(self, player):
        raise NotImplementedError

    def drift(self, target):
        """Move a little towards the player, but never past them."""
        place = pygame.math.Vector2(self.rect.center).move_towards(target, PICKUP_SPEED)
        self.rect.center = self.hitbox.center = round(place.x), round(place.y)

class HealingLeaf(Pickup):
    kind = 'leaf'

    def picture(self):
        return load_image('./graphics/particles/heal/heal.png')

    def needed(self, player):
        return player.health < player.max_health

    def wanted(self, player):
        return player.max_health - player.health >= player.healing(LEAF_HEALING)

    def give(self, player):
        player.heal(player.healing(LEAF_HEALING))

@lru_cache(maxsize = None)
def draw_star(colour):
    image = pygame.Surface((64, 64), pygame.SRCALPHA)
    points = [pygame.math.Vector2(0, -20 if i % 2 == 0 else -9).rotate(i * 36) + (32, 32) for i in range(10)]
    pygame.draw.polygon(image, colour, points)
    pygame.draw.polygon(image, '#111111', points, 3)
    return image

class EnergyStar(Pickup):
    kind = 'star'

    def picture(self):
        return draw_star(MAP_COLOURS[self.kind])

    def needed(self, player):
        return player.energy < player.max_energy

    def wanted(self, player):
        return player.max_energy - player.energy >= STAR_ENERGY * player.max_energy

    def give(self, player):
        player.gain_energy(STAR_ENERGY * player.max_energy)

class ShieldStar(Pickup):
    kind = 'shield'

    def picture(self):
        return draw_star(MAP_COLOURS[self.kind])

    def needed(self, player):
        return not player.shield

    def wanted(self, player):
        return not player.shield

    def give(self, player):
        player.shield = True

class PowerStar(Pickup):
    kind = 'power'

    def picture(self):
        return draw_star(MAP_COLOURS[self.kind])

    def wanted(self, player):
        return not player.power_left()

    def give(self, player):
        player.power_up()

class FallingStar(pygame.sprite.Sprite):
    """Comes down from the sky with a bright tail, and then lies on the ground for a while."""
    def __init__(self, kind, place, groups, ground_groups):
        super().__init__(groups)
        self.kind, self.place, self.ground_groups = kind, pygame.math.Vector2(place), ground_groups
        self.start = gameclock.now()
        self.way = pygame.math.Vector2(STARFALL_WAY)
        self.image = pygame.Surface((110, 200), pygame.SRCALPHA)
        head = pygame.math.Vector2(78, 168)
        side = self.way.rotate(90).normalize() * 13
        pygame.draw.polygon(self.image, (255, 244, 200, 130), [head + side, head - side, head - self.way * 0.24])
        star = draw_star(MAP_COLOURS[kind.kind])
        self.image.blit(star, star.get_rect(center = head))
        self.head = head
        self.rect = self.image.get_rect()
        self.update()

    def update(self):
        share = (gameclock.now() - self.start) / STARFALL_TIME
        self.rect.topleft = self.place - self.way * max(0, 1 - share) - self.head
        if share >= 1:
            self.kill()
            self.kind(self.place, self.ground_groups).end = gameclock.now() + STARFALL_STAYS
