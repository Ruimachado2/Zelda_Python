import pygame
from settings import *

# what is on the map: kind -> (shape, or None for a dot, colour, size, what it is)
MARKS = {'player': (None, MAP_COLOURS['player'], 3, 'You'), 'monster': (None, MAP_COLOURS['monster'], 2, 'Monster'),
         'special': ('special', MAP_COLOURS['special'], 3, 'Special power'), 'golden': ('golden', MAP_COLOURS['golden'], 3, 'Golden monster'),
         'boss': ('boss', MAP_COLOURS['boss'], 4, 'Boss'), 'bounty': ('ring', BOUNTY_COLOUR, 5, 'Bounty'),
         'leaf': ('item', MAP_COLOURS['leaf'], 3, 'Healing leaf'), 'star': ('item', MAP_COLOURS['star'], 3, 'Energy star'),
         'power': ('item', MAP_COLOURS['power'], 3, 'Damage star'), 'shield': ('item', MAP_COLOURS['shield'], 3, 'Shield star'),
         'spring': (None, MAP_COLOURS['spring'], 4, 'Healing pool'), 'shrine': (None, SHRINE_COLOUR, 3, 'Shrine'), 'barrel': ('barrel', BARREL_COLOUR, 3, 'Barrel')}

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

    def put(self, surface, kind, place):
        """The mark of this kind at this place on the screen."""
        shape, colour, size, _ = MARKS[kind]
        size *= 2 if self.large else 1
        if shape in MAP_SHAPES:
            self.mark(surface, shape, colour, place, size)
        else:
            pygame.draw.circle(surface, colour, place, size, 1 if shape == 'ring' else 0)
        self.seen.add(kind)

    def explain(self, surface, font):
        """What the marks beside the large map mean, but only those that are on it now. Returns where that stands."""
        kinds = [kind for kind in MARKS if kind in self.seen]
        widest = max(font.size(MARKS[kind][3])[0] for kind in kinds)
        area = pygame.Rect(self.rect.right + 10, 0, widest + 44, len(kinds) * MAP_WORDS + 12)
        area.bottom = HEIGTH - 10
        shade = pygame.Surface(area.size)
        shade.fill('#222222')
        shade.set_alpha(200) # like the map, it lets the world shine through
        surface.blit(shade, area)
        for i, kind in enumerate(kinds):
            middle = area.top + 6 + MAP_WORDS * i + MAP_WORDS // 2
            self.put(surface, kind, pygame.math.Vector2(area.left + 18, middle))
            words = font.render(MARKS[kind][3], True, 'white')
            surface.blit(words, words.get_rect(midleft = (area.left + 36, middle)))
        return area

    def draw(self, surface, level):
        self.use_size()
        self.seen = set() # kinds of marks
        surface.blit(self.background, self.rect)
        view = pygame.Rect(self.spot(level.visible_sprites.offset), (round(WIDTH * self.scale), round(HEIGTH * self.scale)))
        pygame.draw.rect(surface, MAP_COLOURS['view'], view, 1)
        if level.spring.full:
            self.put(surface, 'spring', self.spot(level.spring.rect.center))
        if level.shrine and not level.shrine.used:
            self.put(surface, 'shrine', self.spot(level.shrine.rect.center))
        for barrel in level.barrel_sprites if self.large else (): # the small map is full enough
            self.put(surface, 'barrel', self.spot(barrel.rect.center))
        for item in level.pickup_sprites:
            self.put(surface, item.kind, self.spot(item.rect.center))
        for enemy in level.enemy_sprites:
            kind = 'boss' if enemy.boss else 'golden' if enemy.golden else 'special' if enemy.variant else 'monster'
            self.put(surface, kind, self.spot(enemy.hitbox.center))
        if level.bounty:
            self.put(surface, 'bounty', self.spot(level.bounty.hitbox.center))
        self.put(surface, 'player', self.spot(level.player.hitbox.center))
        pygame.draw.rect(surface, '#111111', self.rect, 2)
        if self.large:
            self.explain(surface, level.ui.small_font)
