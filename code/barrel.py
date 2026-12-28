import pygame
import gameclock
import options
from settings import *

class Barrel(pygame.sprite.Sprite):
    """Stands in the way until something strikes it, and explodes a moment later."""
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.burst_time = None # when it explodes, once lit
        self.pictures = self.paint(False), self.paint(True)
        self.image = self.pictures[0]
        self.rect = self.image.get_rect(center = pos)
        self.hitbox = self.rect.inflate(0, -10)

    @staticmethod
    def paint(glowing):
        image = pygame.Surface((44, 52), pygame.SRCALPHA)
        body = pygame.Rect(2, 6, 40, 44)
        pygame.draw.rect(image, '#e8633f' if glowing else '#a34a2c', body, border_radius = 12)
        for y in (15, 38):
            pygame.draw.line(image, '#3d3d46', (3, y), (40, y), 4)
        pygame.draw.polygon(image, '#ffd75e', [(22, 19), (29, 27), (22, 35), (15, 27)]) # a warning
        pygame.draw.ellipse(image, '#5b2a1a', (7, 3, 30, 10))
        pygame.draw.rect(image, '#111111', body, 3, border_radius = 12)
        return image

    def light(self):
        """Returns False if it was lit before."""
        if self.burst_time is not None:
            return False
        self.burst_time = gameclock.now() + BARREL_FUSE
        return True

    def update(self):
        if self.burst_time is None:
            return
        self.image = self.pictures[gameclock.now() // 120 % 2 if options.on('flashing') else 1] # or it just glows
        if gameclock.now() >= self.burst_time:
            self.kill()
