import pygame

class Weapon(pygame.sprite.Sprite):
    def __init__(self, player, name, groups):
        super().__init__(groups)
        direction = player.facing
        self.image = pygame.image.load(f'./graphics/weapons/{name}/{direction}.png').convert_alpha()

        body = player.rect
        if direction == 'right':
            self.rect = self.image.get_rect(midleft = body.midright + pygame.math.Vector2(0,16))
        elif direction == 'left':
            self.rect = self.image.get_rect(midright = body.midleft + pygame.math.Vector2(0,16))
        elif direction == 'down':
            self.rect = self.image.get_rect(midtop = body.midbottom + pygame.math.Vector2(-10,0))
        else:
            self.rect = self.image.get_rect(midbottom = body.midtop + pygame.math.Vector2(-10,0))
