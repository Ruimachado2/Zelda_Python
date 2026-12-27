import pygame
from support import import_folder

_cache = {}

def frames_for(name):
    if name not in _cache:
        _cache[name] = import_folder(f'./graphics/particles/{name}')
    return _cache[name]

class FloatingNumber(pygame.sprite.Sprite):
    """Shows how much damage a hit did, drifting upwards for a moment."""
    font = None

    def __init__(self, amount, colour, pos, groups):
        super().__init__(groups)
        if FloatingNumber.font is None:
            FloatingNumber.font = pygame.font.Font('./graphics/font/joystix.ttf', 20)
        text = self.font.render(str(amount), True, colour)
        shadow = self.font.render(str(amount), True, '#111111')
        self.image = pygame.Surface((text.get_width() + 2, text.get_height() + 2), pygame.SRCALPHA)
        self.image.blit(shadow, (2, 2))
        self.image.blit(text, (0, 0))
        self.rect = self.image.get_rect(midbottom = pos)
        self.frames_left = 40

    def update(self):
        self.rect.y -= 1
        self.frames_left -= 1
        if self.frames_left <= 0:
            self.kill()

class Effect(pygame.sprite.Sprite):
    """An animation that plays once where it is created, then removes itself."""
    def __init__(self, name, pos, groups, speed = 0.2):
        super().__init__(groups)
        self.frames = frames_for(name)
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
