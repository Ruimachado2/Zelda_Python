import pygame
from settings import *

class Spring(pygame.sprite.Sprite):
    """A pool that heals the player once per round."""
    flat = True # drawn under everything that stands on the ground

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.rect = pygame.Rect(0, 0, 88, 60)
        self.rect.center = pos
        self.dry()
        self.fill()

    def paint(self, water, light):
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        area = self.image.get_rect()
        pygame.draw.ellipse(self.image, '#5b5b66', area)
        pygame.draw.ellipse(self.image, water, area.inflate(-14, -14))
        pygame.draw.ellipse(self.image, light, pygame.Rect(24, 16, 26, 10))
        pygame.draw.ellipse(self.image, '#111111', area, 3)

    def fill(self):
        self.full = True
        self.paint(MAP_COLOURS['spring'], '#ddfffe')

    def dry(self):
        self.full = False
        self.paint('#6b6250', '#7d7460')

    def helps(self, player):
        return self.full and 0 < player.health <= player.max_health * SPRING_HEALTH and self.rect.colliderect(player.hitbox)

    def use(self, player):
        self.dry()
        player.heal(player.healing(SPRING_HEALING))
        player.gain_energy(player.max_energy)
