import pygame
from functools import lru_cache
from settings import BLOW_RING
from support import import_folder

def frames_for(name):
    return import_folder(f'./graphics/particles/{name}')

@lru_cache(maxsize = None)
def ring_frames():
    """A ring that grows, and gets thinner and paler."""
    first, last = BLOW_RING
    frames = []
    for i in range(6):
        share = i / 5
        picture = pygame.Surface((2 * last, 2 * last), pygame.SRCALPHA)
        pygame.draw.circle(picture, (255, 244, 200, round(230 - 170 * share)), (last, last), first + (last - first) * share, round(9 - 6 * share))
        frames.append(picture)
    return tuple(frames)

class FloatingNumber(pygame.sprite.Sprite):
    """Shows how much damage a hit did, or the points it gave, drifting upwards for a moment."""
    fonts = {} # size -> font

    def __init__(self, amount, colour, pos, groups, frames = 40, size = 20):
        super().__init__(groups)
        if size not in self.fonts:
            self.fonts[size] = pygame.font.Font('./graphics/font/joystix.ttf', size)
        text = self.fonts[size].render(str(amount), True, colour)
        shadow = self.fonts[size].render(str(amount), True, '#111111')
        self.image = pygame.Surface((text.get_width() + 2, text.get_height() + 2), pygame.SRCALPHA)
        self.image.blit(shadow, (2, 2))
        self.image.blit(text, (0, 0))
        self.rect = self.image.get_rect(midbottom = pos)
        self.frames_left = frames

    def update(self):
        self.rect.y -= 1
        self.frames_left -= 1
        if self.frames_left <= 0:
            self.kill()

class Ghost(pygame.sprite.Sprite):
    """What a dodging player leaves behind for a moment: a fading copy."""
    def __init__(self, sprite, groups):
        super().__init__(groups)
        self.image = sprite.image.copy()
        self.rect = sprite.rect.copy()
        self.strength = 110

    def update(self):
        self.strength -= 9
        self.image.set_alpha(self.strength)
        if self.strength <= 0:
            self.kill()

class Bolt(Ghost):
    """Lightning from one place to another, for a moment."""
    def __init__(self, start, end, groups):
        pygame.sprite.Sprite.__init__(self, groups)
        start, end = pygame.math.Vector2(start), pygame.math.Vector2(end)
        aside = (end - start).rotate(90)
        if aside: # two monsters may stand on the same spot
            aside.scale_to_length(10)
        points = [start.lerp(end, i / 6) + aside * (0, 1, -1, 1, -1, 1, 0)[i] for i in range(7)]
        self.rect = pygame.Rect(start, (0, 0)).union(pygame.Rect(end, (0, 0))).inflate(40, 40)
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        points = [point - self.rect.topleft for point in points]
        pygame.draw.lines(self.image, '#5fb4ff', False, points, 7)
        pygame.draw.lines(self.image, 'white', False, points, 3)
        self.strength = 255

class Effect(pygame.sprite.Sprite):
    """An animation that plays once where it is created, then removes itself."""
    def __init__(self, name, pos, groups, speed = 0.2, frames = None):
        super().__init__(groups)
        self.frames = frames or frames_for(name)
        self.frame_index = 0
        self.speed = speed
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center = pos)

    def update(self):
        self.frame_index += self.speed
        if self.frame_index >= len(self.frames):
            self.kill()
            return
        self.image = self.frames[int(self.frame_index)]
        self.rect = self.image.get_rect(center = self.rect.center)
