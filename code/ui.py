import pygame
from settings import *

class UI:
    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        self.health_rect = pygame.Rect(10, 10, 200, 20)
        self.weapon_box = pygame.Rect(10, HEIGTH - 90, 80, 80)
        self.weapon_icons = {
            name: pygame.image.load(f'./graphics/weapons/{name}/full.png').convert_alpha()
            for name in WEAPONS
        }

    def draw(self, player):
        # health bar
        pygame.draw.rect(self.display_surface, '#222222', self.health_rect)
        filled = self.health_rect.copy()
        filled.width = self.health_rect.width * player.health // PLAYER_HEALTH
        pygame.draw.rect(self.display_surface, 'red', filled)
        pygame.draw.rect(self.display_surface, '#111111', self.health_rect, 3)

        # current weapon
        pygame.draw.rect(self.display_surface, '#222222', self.weapon_box)
        pygame.draw.rect(self.display_surface, '#111111', self.weapon_box, 3)
        icon = self.weapon_icons[player.weapon_name]
        self.display_surface.blit(icon, icon.get_rect(center = self.weapon_box.center))
