import pygame
from support import import_folder

_cache = {}

def frames_for(name):
    if name not in _cache:
        _cache[name] = import_folder(f'./graphics/particles/{name}')
    return _cache[name]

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
