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

    @staticmethod
    def mark(surface, shape, colour, place, size):
        points = [place + pygame.math.Vector2(corner) * size for corner in MAP_SHAPES[shape]]
        pygame.draw.polygon(surface, colour, points)
        if size > 5: # large enough for an edge
            pygame.draw.polygon(surface, '#111111', points, 1)

    def draw(self, surface, level):
        self.use_size()
        more = 2 if self.large else 1 # larger dots
        surface.blit(self.background, self.rect)
        view = pygame.Rect(self.spot(level.visible_sprites.offset), (round(WIDTH * self.scale), round(HEIGTH * self.scale)))
        pygame.draw.rect(surface, MAP_COLOURS['view'], view, 1)
        if level.spring.full:
            pygame.draw.circle(surface, MAP_COLOURS['spring'], self.spot(level.spring.rect.center), 4 * more)
        if level.shrine and not level.shrine.used:
            pygame.draw.circle(surface, SHRINE_COLOUR, self.spot(level.shrine.rect.center), 3 * more)
        for item in level.pickup_sprites:
            self.mark(surface, 'item', MAP_COLOURS[item.kind], self.spot(item.rect.center), 3 * more)
        for enemy in level.enemy_sprites:
            kind = 'boss' if enemy.boss else 'golden' if enemy.golden else 'special' if enemy.variant else None
            if kind:
                self.mark(surface, kind, MAP_COLOURS[kind], self.spot(enemy.hitbox.center), (4 if enemy.boss else 3) * more)
            else:
                pygame.draw.circle(surface, MAP_COLOURS['monster'], self.spot(enemy.hitbox.center), 2 * more)
        if level.bounty:
            pygame.draw.circle(surface, BOUNTY_COLOUR, self.spot(level.bounty.hitbox.center), 5 * more, 1)
        pygame.draw.circle(surface, MAP_COLOURS['player'], self.spot(level.player.hitbox.center), 3 * more)
        pygame.draw.rect(surface, '#111111', self.rect, 2)
