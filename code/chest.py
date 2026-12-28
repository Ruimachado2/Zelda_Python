import pygame
import gameclock
from particles import Effect
from settings import *

class Chest(pygame.sprite.Sprite):
    """Hidden somewhere in each round, and opened by touching it."""
    flat = True # drawn under everything that stands on the ground

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.opened = False
        self.next_sparkle = 0
        self.rect = pygame.Rect(0, 0, 52, 42)
        self.rect.center = pos
        self.paint()

    def paint(self):
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        area = self.image.get_rect()
        pygame.draw.rect(self.image, '#8a5a2b', area, border_radius = 6)
        if self.opened:
            pygame.draw.rect(self.image, '#2b1a0c', area.inflate(-12, -16), border_radius = 4)
        else:
            pygame.draw.rect(self.image, '#a8703a', (0, 0, 52, 18), border_radius = 6)
            pygame.draw.rect(self.image, '#ffd75e', (21, 12, 10, 14))
            pygame.draw.line(self.image, '#111111', (0, 18), (52, 18), 3)
        pygame.draw.rect(self.image, '#111111', area, 3, border_radius = 6)

    def open(self):
        self.opened = True
        self.paint()

    def update(self):
        now = gameclock.now()
        if not self.opened and now >= self.next_sparkle:
            self.next_sparkle = now + CHEST_SPARKLE
            Effect('sparkle', self.rect.center, self.groups()[0])
