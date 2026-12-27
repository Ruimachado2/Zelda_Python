import pygame
from settings import *
from support import import_folder
from weapon import Weapon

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

        self.weapon_name = 'sword'
        self.weapon = None
        self.attacking = False
        self.switch_held = False
        self.attack_time = 0
        self.attack_sound = pygame.mixer.Sound('./audio/sword.wav')
        self.attack_sound.set_volume(0.3)

    def import_animations(self):
        names = [d + s for d in ('up', 'down', 'left', 'right') for s in ('', '_idle', '_attack')]
        self.animations = {name: import_folder('./graphics/player/' + name) for name in names}

    def update_status(self):
        if self.direction.x > 0: self.facing = 'right'
        elif self.direction.x < 0: self.facing = 'left'
        elif self.direction.y > 0: self.facing = 'down'
        elif self.direction.y < 0: self.facing = 'up'

        if self.attacking:
            self.status = self.facing + '_attack'
        elif self.direction.magnitude() != 0:
            self.status = self.facing
        else:
            self.status = self.facing + '_idle'

    def animate(self):
        frames = self.animations[self.status]
        self.frame_index = (self.frame_index + self.animation_speed) % len(frames)
        self.image = frames[int(self.frame_index)]
        self.rect = self.image.get_rect(center = self.hitbox.center)

    def input(self):
        if self.attacking:
            return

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

        # switch once per key press, not every frame the key is down
        if keys[pygame.K_q] and not self.switch_held:
            names = list(WEAPONS)
            self.weapon_name = names[(names.index(self.weapon_name) + 1) % len(names)]
        self.switch_held = keys[pygame.K_q]

        if keys[pygame.K_SPACE]:
            self.start_attack()

    def start_attack(self):
        self.update_status() # face the way we are heading before swinging
        self.attacking = True
        self.attack_time = pygame.time.get_ticks()
        self.direction.update(0, 0)
        self.weapon = Weapon(self, self.weapon_name, self.groups()[0])
        self.attack_sound.play()

    def cooldowns(self):
        duration = ATTACK_TIME + WEAPONS[self.weapon_name]['cooldown']
        if self.attacking and pygame.time.get_ticks() - self.attack_time >= duration:
            self.attacking = False
            self.weapon.kill()
            self.weapon = None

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
        self.cooldowns()
        self.input()
        self.update_status()
        self.move(self.speed)
        self.animate()


