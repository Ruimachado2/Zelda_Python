import pygame

class Entity(pygame.sprite.Sprite):
    """A sprite that moves and collides with obstacles. Used by the player and monsters."""
    def __init__(self, groups, obstacle_sprites):
        super().__init__(groups)
        self.obstacle_sprites = obstacle_sprites
        self.direction = pygame.math.Vector2()
        self.frame_index = 0
        self.animation_speed = 0.15

    def set_hitbox(self, narrower, shorter):
        self.hitbox = self.rect.inflate(-narrower, -shorter)
        # Rect only stores whole numbers, so keep the exact position separately
        self.pos = pygame.math.Vector2(self.hitbox.center)

    def move(self, speed):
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

    def shove(self, push):
        """Move by push without changing where the entity is heading."""
        heading = self.direction
        self.direction = pygame.math.Vector2(push)
        self.move(push.length())
        self.direction = heading

    def collision(self, direction):
        hit = False
        for other in self.obstacle_sprites.touching(self.hitbox):
            # an earlier push may already have moved us clear of this one
            if not other.colliderect(self.hitbox):
                continue
            if direction == 'horizontal' and self.direction.x:
                if self.direction.x > 0: # moving right
                    self.hitbox.right = other.left
                else:
                    self.hitbox.left = other.right
                hit = True
            if direction == 'vertical' and self.direction.y:
                if self.direction.y > 0: # moving down
                    self.hitbox.bottom = other.top
                else:
                    self.hitbox.top = other.bottom
                hit = True
        return hit

    def animate_frames(self, frames):
        self.frame_index = (self.frame_index + self.animation_speed) % len(frames)
        self.image = frames[int(self.frame_index)]
        self.rect = self.image.get_rect(center = self.hitbox.center)
