import pygame
from settings import *

class MiniMap:
    """The whole world in a corner of the screen, with a dot for everything that matters."""
    shown = True # shared, so it stays as chosen in the next round

    def __init__(self, world_size, solid_sprites):
        size = [round(length * MAP_SCALE) for length in world_size]
        self.background = pygame.Surface(size)
        self.background.fill(MAP_COLOURS['ground'])
        for sprite in solid_sprites:
            area = [round(value * MAP_SCALE) for value in sprite.rect]
            pygame.draw.rect(self.background, MAP_COLOURS['wall'], area)
        self.background.set_alpha(235)
        self.rect = self.background.get_rect(bottomright = (WIDTH - 10, HEIGTH - 10))

    def spot(self, place):
        """Where a place in the world is on the screen."""
        return pygame.math.Vector2(place) * MAP_SCALE + self.rect.topleft

    def draw(self, surface, level):
        surface.blit(self.background, self.rect)
        view = pygame.Rect(self.spot(level.visible_sprites.offset), (round(WIDTH * MAP_SCALE), round(HEIGTH * MAP_SCALE)))
        pygame.draw.rect(surface, MAP_COLOURS['view'], view, 1)
        if level.spring.full:
            pygame.draw.circle(surface, MAP_COLOURS['spring'], self.spot(level.spring.rect.center), 4)
        for item in level.pickup_sprites:
            pygame.draw.circle(surface, MAP_COLOURS[item.kind], self.spot(item.rect.center), 2)
        for enemy in level.enemy_sprites:
            colour, size = (MAP_COLOURS['boss'], 4) if enemy.boss else (MAP_COLOURS['golden'], 3) if enemy.golden else (MAP_COLOURS['special'], 3) if enemy.variant else (MAP_COLOURS['monster'], 2)
            pygame.draw.circle(surface, colour, self.spot(enemy.hitbox.center), size)
        pygame.draw.circle(surface, MAP_COLOURS['player'], self.spot(level.player.hitbox.center), 3)
        pygame.draw.rect(surface, '#111111', self.rect, 2)
