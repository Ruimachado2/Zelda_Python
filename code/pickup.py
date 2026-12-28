import pygame
from functools import lru_cache
from settings import *
from support import load_image

class Pickup(pygame.sprite.Sprite):
    """Lies on the ground until the player walks over it and can use it."""
    kind = None # its name in MAP_COLOURS

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = self.picture()
        self.rect = self.image.get_rect(center = pos)
        self.hitbox = self.rect.inflate(-24, -24)

    def use(self, player):
        """Give it to the player. Returns False if it is not needed now."""
        raise NotImplementedError

class HealingLeaf(Pickup):
    kind = 'leaf'

    def picture(self):
        return load_image('./graphics/particles/heal/heal.png')

    def use(self, player):
        if player.health >= player.max_health:
            return False
        player.heal(LEAF_HEALING * player.max_health)
        return True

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

    def use(self, player):
        if player.energy >= player.max_energy:
            return False
        player.gain_energy(STAR_ENERGY * player.max_energy)
        return True

class PowerStar(Pickup):
    kind = 'power'

    def picture(self):
        return draw_star(MAP_COLOURS[self.kind])

    def use(self, player):
        player.power_up()
        return True
