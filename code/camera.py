"""Draws the world around the player."""
import pygame
from functools import lru_cache
import options
from settings import OUTLINE

@lru_cache(maxsize = None)
def load_floor():
    return pygame.image.load('./graphics/tilemap/ground.png').convert() # without transparency it draws faster

@lru_cache(maxsize = 256)
def draw_outline(image):
    """A white line around what is drawn in a picture, to be seen on every ground. The result is larger by OUTLINE + 1 on each side."""
    shape = pygame.mask.from_surface(image)
    edge = OUTLINE + 1
    outline = pygame.Surface((image.get_width() + 2 * edge, image.get_height() + 2 * edge), pygame.SRCALPHA)
    for colour, reach in (('#111111', OUTLINE + 1), ('white', OUTLINE)):
        silhouette = shape.to_surface(setcolor = colour, unsetcolor = (0, 0, 0, 0))
        for turn in range(0, 360, 45):
            outline.blit(silhouette, pygame.math.Vector2(edge, edge) + pygame.math.Vector2(reach, 0).rotate(turn))
    # nothing behind the picture itself, which is see-through while a monster flickers after a hit
    outline.blit(shape.to_surface(setcolor = 'white', unsetcolor = (0, 0, 0, 0)), (edge, edge), special_flags = pygame.BLEND_RGBA_SUB)
    return outline

class YSortCameraGroup(pygame.sprite.Group):
    def __init__(self):

        # general setup
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.half_width = self.display_surface.get_size()[0] // 2
        self.half_height = self.display_surface.get_size()[1] // 2
        self.offset = pygame.math.Vector2()
        self.shake = 0 # frames of camera shake left

        # creating floor
        self.floor_surface = load_floor()
        self.floor_rect = self.floor_surface.get_rect(topleft = (0,0))

    def custom_draw(self, player):
        # get offset
        self.offset.x = player.rect.centerx - self.half_width
        self.offset.y = player.rect.centery - self.half_height

        if self.shake:
            # left and right in turn, getting weaker
            self.offset.x += self.shake if self.shake % 4 < 2 else -self.shake
            self.shake -= 1

        # stop at the map edges instead of showing black
        width, height = self.display_surface.get_size()
        self.offset.x = max(0, min(self.offset.x, self.floor_rect.width - width))
        self.offset.y = max(0, min(self.offset.y, self.floor_rect.height - height))

        # drawing floor
        floor_offset_pos = self.floor_rect.topleft - self.offset
        self.display_surface.blit(self.floor_surface, floor_offset_pos)

        # only what is on the screen; a shadow may reach a little further than its sprite
        view = self.display_surface.get_rect(topleft = self.offset).inflate(40, 80)
        near = [sprite for sprite in self.sprites() if view.colliderect(sprite.rect)]
        for sprite in sorted(near, key = lambda sprite: (not getattr(sprite, 'flat', False), sprite.rect.centery)):
            if hasattr(sprite, 'shadow'):
                self.display_surface.blit(sprite.shadow, sprite.shadow_place().topleft - self.offset)
            offset_position = sprite.rect.topleft - self.offset
            if getattr(sprite, 'outlined', False) and options.on('outlines'):
                self.display_surface.blit(draw_outline(getattr(sprite, 'shape', sprite.image)), offset_position - (OUTLINE + 1, OUTLINE + 1))
            self.display_surface.blit(sprite.image, offset_position)
