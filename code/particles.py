import pygame
from support import import_folder

def frames_for(name):
    return import_folder(f'./graphics/particles/{name}')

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
