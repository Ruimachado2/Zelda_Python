import pygame
from settings import *
from entity import Entity
from support import import_folder

class Enemy(Entity):
    def __init__(self, name, pos, groups, obstacle_sprites):
        super().__init__(groups, obstacle_sprites)
        self.name = name
        self.stats = MONSTERS[name]
        self.animations = {
            status: import_folder(f'./graphics/monsters/{name}/{status}')
            for status in ('idle', 'move', 'attack')
        }
        self.status = 'idle'
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(topleft = pos)
        self.set_hitbox(10)

    def think(self, player):
        to_player = pygame.math.Vector2(player.hitbox.center) - self.hitbox.center
        distance = to_player.magnitude()
        self.direction.update(0, 0)

        if distance <= self.stats['attack_radius']:
            self.status = 'attack'
        elif distance <= self.stats['notice_radius']:
            self.status = 'move'
            self.direction.update(to_player)
        else:
            self.status = 'idle'

    def update(self):
        if self.direction.magnitude() != 0:
            self.move(self.stats['speed'])
        self.animate_frames(self.animations[self.status])
