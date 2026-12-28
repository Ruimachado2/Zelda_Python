import pygame
from functools import lru_cache
from settings import *
from support import load_image

class Pickup(pygame.sprite.Sprite):
    """Lies on the ground until the player comes near and can use it."""
    kind = None # its name in MAP_COLOURS

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = self.picture()
        self.rect = self.image.get_rect(center = pos)
        self.hitbox = self.rect.inflate(-24, -24)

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
        return player.max_health - player.health >= LEAF_HEALING * player.max_health

    def give(self, player):
        player.heal(LEAF_HEALING * player.max_health)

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
