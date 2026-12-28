import pygame
from settings import *

class Shrine(pygame.sprite.Sprite):
    """A stone that takes health and gives damage for the rest of the round, once, when it is struck."""
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.used = False
        self.rect = pygame.Rect(0, 0, 56, 84)
        self.rect.center = pos
        self.hitbox = pygame.Rect(0, 0, 56, 44)
        self.hitbox.midbottom = self.rect.midbottom
        self.paint()

    def paint(self):
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        stone = [(14, 10), (28, 2), (42, 10), (46, 66), (10, 66)]
        pygame.draw.rect(self.image, '#6d6d7a', (0, 62, 56, 22), border_radius = 5)
        pygame.draw.rect(self.image, '#111111', (0, 62, 56, 22), 3, border_radius = 5)
        pygame.draw.polygon(self.image, '#8d8d9b', stone)
        pygame.draw.polygon(self.image, '#111111', stone, 3)
        gem = [(28, 18), (38, 34), (28, 50), (18, 34)]
        pygame.draw.polygon(self.image, '#3d3d46' if self.used else '#e8433f', gem)
        pygame.draw.polygon(self.image, '#111111', gem, 3)

    def use(self):
        self.used = True
        self.paint()
