import pygame
from settings import *

class MiniMap:
    """The whole world in a corner of the screen, with a dot for everything that matters."""
    shown = True # shared, so it stays as chosen in the next round
    large = False # the same

    def __init__(self, world_size, solid_sprites):
        self.world_size, self.solid_sprites = world_size, solid_sprites
        self.pictures = {} # large or not -> (scale, background, place)

    @classmethod
    def change(cls):
        """Small, then large, then hidden."""
        if cls.shown and not cls.large:
            cls.large = True
        else:
            cls.shown, cls.large = not cls.shown, False

    def use_size(self):
        if self.large not in self.pictures:
            self.pictures[self.large] = self.paint(MAP_SCALE * (BIG_MAP if self.large else 1))
        self.scale, self.background, self.rect = self.pictures[self.large]

    def paint(self, scale):
        size = [round(length * scale) for length in self.world_size]
        background = pygame.Surface(size)
        background.fill(MAP_COLOURS['ground'])
        for sprite in self.solid_sprites:
            pygame.draw.rect(background, MAP_COLOURS['wall'], [round(value * scale) for value in sprite.rect])
        background.set_alpha(200 if self.large else 235)
        return scale, background, background.get_rect(**({'center': (WIDTH // 2, HEIGTH // 2)} if self.large else {'bottomright': (WIDTH - 10, HEIGTH - 10)}))

    def spot(self, place):
        """Where a place in the world is on the screen."""
        self.use_size()
        return pygame.math.Vector2(place) * self.scale + self.rect.topleft

    def draw(self, surface, level):
        self.use_size()
        more = 2 if self.large else 1 # larger dots
        surface.blit(self.background, self.rect)
        view = pygame.Rect(self.spot(level.visible_sprites.offset), (round(WIDTH * self.scale), round(HEIGTH * self.scale)))
        pygame.draw.rect(surface, MAP_COLOURS['view'], view, 1)
        if level.spring.full:
            pygame.draw.circle(surface, MAP_COLOURS['spring'], self.spot(level.spring.rect.center), 4 * more)
        for item in level.pickup_sprites:
            pygame.draw.circle(surface, MAP_COLOURS[item.kind], self.spot(item.rect.center), 2 * more)
        for enemy in level.enemy_sprites:
            colour, size = (MAP_COLOURS['boss'], 4) if enemy.boss else (MAP_COLOURS['golden'], 3) if enemy.golden else (MAP_COLOURS['special'], 3) if enemy.variant else (MAP_COLOURS['monster'], 2)
            pygame.draw.circle(surface, colour, self.spot(enemy.hitbox.center), size * more)
        pygame.draw.circle(surface, MAP_COLOURS['player'], self.spot(level.player.hitbox.center), 3 * more)
        pygame.draw.rect(surface, '#111111', self.rect, 2)
