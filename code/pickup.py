import pygame

class HealingLeaf(pygame.sprite.Sprite):
    """Left behind by some monsters; heals the player who walks over it."""
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.image.load('./graphics/particles/heal/heal.png').convert_alpha()
        self.rect = self.image.get_rect(center = pos)
        self.hitbox = self.rect.inflate(-24, -24)
