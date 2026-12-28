import pygame
from support import load_image
from magic import DIRECTIONS

class Weapon(pygame.sprite.Sprite):
    def __init__(self, player, name, groups):
        super().__init__(groups)
        direction = self.direction = player.facing
        self.image = load_image(f'./graphics/weapons/{name}/{direction}.png')

        body = player.rect
        if direction == 'right':
            self.rect = self.image.get_rect(midleft = body.midright + pygame.math.Vector2(0,16))
        elif direction == 'left':
            self.rect = self.image.get_rect(midright = body.midleft + pygame.math.Vector2(0,16))
        elif direction == 'down':
            self.rect = self.image.get_rect(midtop = body.midbottom + pygame.math.Vector2(-10,0))
        else:
            self.rect = self.image.get_rect(midbottom = body.midtop + pygame.math.Vector2(-10,0))

        # what the swing hits: the blade plus the half of the player facing it,
        # so a monster pressed against the player cannot stand where no swing lands
        front = body.copy()
        if direction in ('left', 'right'):
            front.width //= 2
        else:
            front.height //= 2
        if direction == 'right':
            front.right = body.right
        elif direction == 'down':
            front.bottom = body.bottom
        self.swing = pygame.sprite.Sprite()
        self.swing.rect = front.union(self.rect)
        self.swing.mask = pygame.mask.Mask(self.swing.rect.size, fill = True)

    def lengthen(self, more):
        """Reach this many px further, with a streak of light to show it."""
        way = pygame.math.Vector2(DIRECTIONS[self.direction])
        whole = self.rect.union(self.rect.move(way * more))
        tip = pygame.math.Vector2(self.rect.center) + way.elementwise() * self.rect.size / 2 - whole.topleft
        side = way.rotate(90) * 9
        image = pygame.Surface(whole.size, pygame.SRCALPHA)
        pygame.draw.polygon(image, (255, 236, 170, 170), [tip + side - way * 16, tip + way * more, tip - side - way * 16])
        image.blit(self.image, pygame.math.Vector2(self.rect.topleft) - whole.topleft)
        self.image, self.rect = image, whole
        self.swing.rect = self.swing.rect.union(whole)
        self.swing.mask = pygame.mask.Mask(self.swing.rect.size, fill = True)

    def glow(self):
        self.image = self.image.copy() # the original is shared
        self.image.fill((120, 90, 0), special_flags = pygame.BLEND_RGB_ADD)
