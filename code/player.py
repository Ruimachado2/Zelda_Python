import pygame
from settings import *
from support import import_folder

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites):
        super().__init__(groups)
        self.import_animations()
        self.facing = 'down'
        self.status = 'down_idle'
        self.frame_index = 0
        self.animation_speed = 0.15
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(topleft = pos)
        self.hitbox = self.rect.inflate(0,-26)

        self.direction = pygame.math.Vector2()
        self.speed = 5
        # Rect only stores whole numbers, so keep the exact position separately
        self.pos = pygame.math.Vector2(self.hitbox.center)

        self.obstacle_sprites = obstacle_sprites

    def import_animations(self):
        names = [d + s for d in ('up', 'down', 'left', 'right') for s in ('', '_idle', '_attack')]
        self.animations = {name: import_folder('./graphics/player/' + name) for name in names}

    def update_status(self):
        if self.direction.x > 0: self.facing = 'right'
        elif self.direction.x < 0: self.facing = 'left'
        elif self.direction.y > 0: self.facing = 'down'
        elif self.direction.y < 0: self.facing = 'up'

        moving = self.direction.magnitude() != 0
        self.status = self.facing if moving else self.facing + '_idle'

    def animate(self):
        frames = self.animations[self.status]
        self.frame_index = (self.frame_index + self.animation_speed) % len(frames)
        self.image = frames[int(self.frame_index)]
        self.rect = self.image.get_rect(center = self.hitbox.center)

    def input(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_UP]:
            self.direction.y = -1
        elif keys[pygame.K_DOWN]:
            self.direction.y = 1
        else:
            self.direction.y = 0

        if keys[pygame.K_LEFT]:
            self.direction.x = -1
        elif keys[pygame.K_RIGHT]:
            self.direction.x = 1
        else:
            self.direction.x = 0

    def move(self,speed):
        if self.direction.magnitude() != 0:
            self.direction = self.direction.normalize()
        
        self.pos.x += self.direction.x * speed
        self.hitbox.centerx = round(self.pos.x)
        if self.collision('horizontal'):
            self.pos.x = self.hitbox.centerx

        self.pos.y += self.direction.y * speed
        self.hitbox.centery = round(self.pos.y)
        if self.collision('vertical'):
            self.pos.y = self.hitbox.centery
        self.rect.center = self.hitbox.center

    def collision(self, direction):
        hit = False
        for sprite in self.obstacle_sprites:
            if not sprite.hitbox.colliderect(self.hitbox):
                continue
            if direction == 'horizontal' and self.direction.x:
                if self.direction.x > 0: # moving right
                    self.hitbox.right = sprite.hitbox.left
                else:
                    self.hitbox.left = sprite.hitbox.right
                hit = True
            if direction == 'vertical' and self.direction.y:
                if self.direction.y > 0: # moving down
                    self.hitbox.bottom = sprite.hitbox.top
                else:
                    self.hitbox.top = sprite.hitbox.bottom
                hit = True
        return hit

    def update(self):
        # update and draw the game
        self.input()
        self.update_status()
        self.move(self.speed)
        self.animate()


