"""Places on the ground that are about to become dangerous, for the player and for monsters."""
import pygame
import gameclock
from particles import Effect
from settings import *

class Hazard:
    def __init__(self, pos, radius, delay, damage, monster_damage, cause, effect):
        self.pos = pygame.math.Vector2(pos)
        self.radius = radius
        self.start = gameclock.now()
        self.delay = delay # ms until it happens
        self.damage = damage # to the player
        self.monster_damage = monster_damage
        self.cause = cause # what the end screen calls it
        self.effect = effect
        self.kills = 0

    def share(self):
        """How much of the warning is over, from 0 to 1."""
        return min(1, (gameclock.now() - self.start) / self.delay)

    def reaches(self, entity):
        return self.pos.distance_to(entity.hitbox.center) <= self.radius + 12

class Hazards(list):
    def update(self, level):
        for hazard in [hazard for hazard in self if hazard.share() >= 1]:
            if hazard not in self:
                continue # it was ink, and one before it just killed the squid
            self.remove(hazard)
            Effect(hazard.effect, hazard.pos, level.visible_sprites, 0.3)
            for enemy in level.enemy_sprites.sprites():
                if hazard.monster_damage and hazard.reaches(enemy):
                    level.hit_enemy(enemy, hazard.monster_damage, hazard, hazard.pos, sneak = 1, own = False)
            for barrel in level.barrel_sprites:
                if hazard.monster_damage and hazard.reaches(barrel):
                    level.light_barrel(barrel)
            if hazard.reaches(level.player) and level.player.take_damage(hazard.damage):
                level.player.remember_hit(hazard.cause, hazard.pos)
