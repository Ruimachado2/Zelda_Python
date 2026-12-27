import pygame
from settings import *

class UI:
    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        self.big_font = pygame.font.Font('./graphics/font/joystix.ttf', 48)
        self.small_font = pygame.font.Font('./graphics/font/joystix.ttf', 20)
        self.health_rect = pygame.Rect(10, 10, 200, 20)
        self.weapon_box = pygame.Rect(10, HEIGTH - 90, 80, 80)
        self.weapon_icons = {
            name: pygame.image.load(f'./graphics/weapons/{name}/full.png').convert_alpha()
            for name in WEAPONS
        }

    def banner(self, title, *lines):
        """Dim the screen and show a heading with smaller lines under it."""
        shade = pygame.Surface(self.display_surface.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        self.display_surface.blit(shade, (0, 0))

        y = HEIGTH // 2 - 60
        for font, text in [(self.big_font, title)] + [(self.small_font, line) for line in lines]:
            surface = font.render(text, True, 'white')
            self.display_surface.blit(surface, surface.get_rect(center = (WIDTH // 2, y)))
            y += surface.get_height() + 16

    def draw(self, player, score):
        text = self.small_font.render(f'SCORE {score}', True, 'white', '#222222')
        self.display_surface.blit(text, text.get_rect(topright = (WIDTH - 10, 10)))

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
