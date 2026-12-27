import pygame
from settings import *
from particles import frames_for

DIRECTIONS = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}

class Fireball(pygame.sprite.Sprite):
    """Flies straight ahead until it hits something or burns out."""
    def __init__(self, player, groups):
        super().__init__(groups)
        self.frames = frames_for('flame/frames')
        self.frame_index = 0
        self.direction = pygame.math.Vector2(DIRECTIONS[player.facing])
        self.travelled = 0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center = player.rect.center + self.direction * 40)

    def update(self):
        self.rect.center += self.direction * FIREBALL_SPEED
        self.travelled += FIREBALL_SPEED
        self.frame_index = (self.frame_index + 0.3) % len(self.frames)
        self.image = self.frames[int(self.frame_index)]
        self.rect = self.image.get_rect(center = self.rect.center)
        if self.travelled >= FIREBALL_RANGE:
            self.kill()
