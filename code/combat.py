"""Everything that hurts monsters, and what the player gets for it."""
import controls
import gameclock
import loot
import options
import pygame
from settings import *
from hazards import Hazard
from magic import ReturnedFlame
from particles import Bolt, Effect, FloatingNumber, ring_frames

class Combat:
    """A part of Level, which has all the attributes used here."""
    def hit_enemy(self, enemy, damage, swing, source, finisher = False, push = 1, sneak = SNEAK_DAMAGE, own = True):
        """Hurt a monster, and settle everything that follows if it dies. Upgrades count only for the player's own hits."""
        health = enemy.health
        if finisher:
            damage *= FINISHER_DAMAGE
        stunned = enemy.stunned()
        if stunned:
            damage *= STUNNED_DAMAGE
        blocked = enemy.variant == 'stony' and not stunned
        if blocked:
            damage *= STONY_SHARE
        unnoticed = sneak > 1 and not enemy.alert and not enemy.boss
        if unnoticed:
            damage *= sneak
        points = enemy.take_damage(round(damage * (self.player.damage_factor() * self.blessing if own else 1)), swing, source, push * (FINISHER_KNOCKBACK if finisher else 1))
        if points and enemy.variant:
            self.special_kills.add(enemy.variant)
        if points and isinstance(swing, Hazard):
            self.hazard_kills += 1
            swing.kills += 1
            self.best_blast = max(self.best_blast, swing.kills)
        if points and own:
            self.weapons_used.add(self.player.weapon_name)
        if points:
            self.settle_bounty(enemy)
            self.kills[enemy.name] = self.kills.get(enemy.name, 0) + 1
            self.combo = self.current_combo() + 1
            self.best_combo = max(self.best_combo, self.combo)
            self.last_kill = gameclock.now()
            self.player.drain()
            if self.combo > 1:
                self.player.gain_energy(COMBO_ENERGY)
            gained = round(points * self.combo_factor() * self.reward)
            self.score += gained
            plain = round(points * self.reward)
            self.earned['monsters'] += plain
            self.earned['quick kills'] += gained - plain
            FloatingNumber(f'+{gained}', '#9dff7a', enemy.rect.midtop, self.number_sprites, 60)
        if enemy.health < health:
            self.player.sneak_attacks += unnoticed and own
        strong = (finisher or stunned or unnoticed) and not blocked
        if enemy.health < health and options.on('numbers'):
            FloatingNumber(health - enemy.health, '#a9b4bd' if blocked else '#ffd75e' if strong else 'white', enemy.hitbox.midtop, self.number_sprites, size = 28 if strong else 20)
        if enemy.variant == 'fiery' and not enemy.alive():
            self.hazards.append(Hazard(enemy.hitbox.center, BLAST_RADIUS, BLAST_DELAY, BLAST_DAMAGE, BLAST_MONSTER_DAMAGE, enemy.title(), 'smoke_orange'))
        if not enemy.alive():
            self.scare_others(enemy)
        if enemy.boss and not enemy.alive():
            self.player.heal(self.player.max_health) # the reward for a boss
            self.end_attacks_of(enemy)
        elif not enemy.alive():
            loot.leave(enemy, self.player.luck, [self.visible_sprites, self.pickup_sprites])

    def end_attacks_of(self, boss):
        """Ink and flames that a giant has sent out vanish with it."""
        title = boss.title()
        for hazard in [hazard for hazard in self.hazards if hazard.cause == title]:
            self.hazards.remove(hazard)
            Effect('smoke', hazard.pos, self.visible_sprites)
        for flame in [flame for flame in self.flame_sprites if flame.thrower == title]:
            flame.kill()
            Effect('smoke_orange', flame.rect.center, self.visible_sprites)

    def current_combo(self):
        return self.combo if gameclock.now() - self.last_kill < COMBO_TIME + self.player.combo_time else 0

    def combo_left(self):
        """How much of the time for the next quick kill is left, from 1 to 0."""
        return max(0, 1 - (gameclock.now() - self.last_kill) / (COMBO_TIME + self.player.combo_time)) if self.combo else 0

    def combo_factor(self):
        return 1 + COMBO_STEP * (max(1, min(self.current_combo(), COMBO_LIMIT)) - 1)

    def player_attack(self):
        if self.player.weapon:
            weapon = WEAPONS[self.player.weapon_name]
            damage = weapon['damage'] * (DASH_STRIKE_DAMAGE if self.player.dash_strike else 1)
            for enemy in pygame.sprite.spritecollide(self.player.weapon.swing, self.enemy_sprites, False):
                # images have empty corners, so check that the drawn pixels really touch
                if not pygame.sprite.collide_mask(self.player.weapon.swing, enemy):
                    continue
                if self.player.landed():
                    self.player.gain_energy(weapon.get('energy', 0))
                    if self.player.finisher:
                        self.player.gain_energy(weapon.get('more_energy', 0))
                new = self.player.attack_time not in enemy.recent_hits
                if weapon.get('interrupts') and new:
                    enemy.interrupt()
                self.hit_enemy(enemy, damage, self.player.attack_time, self.player.hitbox.center, self.player.finisher,
                               weapon.get('push', 1), weapon.get('sneak', SNEAK_DAMAGE))
                if new and self.player.finisher:
                    self.show_blow(enemy.hitbox.center)
                if new and self.player.finisher and 'stuns' in weapon:
                    enemy.stun(weapon['stuns'])
                if new and self.player.finisher and 'again' in weapon:
                    self.second_hits.append((gameclock.now() + AGAIN_TIME, enemy, damage * weapon['again']))

    def hit_again(self):
        """The second hit of a rapier's finishing blow follows the monster, wherever the first one pushed it."""
        due = [hit for hit in self.second_hits if gameclock.now() >= hit[0]]
        self.second_hits = [hit for hit in self.second_hits if hit not in due]
        for _, enemy, damage in due:
            if enemy.alive():
                Effect('sparkle', enemy.hitbox.center, self.visible_sprites)
                self.hit_enemy(enemy, damage, object(), enemy.hitbox.center, True, push = 0, sneak = 1)

    def show_blow(self, place):
        """A finishing blow is felt as well as seen, unless the player has switched that off."""
        if options.on('flashing'):
            Effect('ring', place, self.visible_sprites, 0.5, ring_frames())
        if options.on('shake'):
            self.visible_sprites.shake = max(self.visible_sprites.shake, BLOW_SHAKE)
            controls.rumble(0.3, 80)

    def return_flames(self):
        """A swing that begins just as a flame arrives sends it back."""
        player = self.player
        if not player.weapon or gameclock.now() - player.attack_time > WEAPONS[player.weapon_name].get('returns', RETURN_TIME):
            return
        for flame in self.flame_sprites.sprites():
            if flame.hitbox.colliderect(player.weapon.swing.rect):
                flame.kill()
                ReturnedFlame(flame, [self.visible_sprites, player.spell_sprites])
                Effect('sparkle', flame.rect.center, self.visible_sprites)
                player.returned_flames += 1

    def spell_hits(self):
        for spell in self.player.spell_sprites:
            touched = [enemy for enemy in pygame.sprite.spritecollide(spell, self.enemy_sprites, False)
                       if spell.mark not in enemy.recent_hits and pygame.sprite.collide_mask(spell, enemy)]
            for enemy in touched:
                # the spell itself marks the hit, and pushes the way it was flying
                damage = spell.damage
                if spell.burns and enemy.chilled():
                    damage *= MELT_DAMAGE
                    enemy.chilled_until = 0
                    Effect('smoke', enemy.rect.center, self.visible_sprites) # steam
                self.hit_enemy(enemy, damage, spell.mark, enemy.hitbox.center - spell.direction)
                if spell.burns and not self.rain:
                    enemy.ignite()
            if touched and spell.mark == self.player.attack_time:
                self.player.landed() # a wave is part of its swing, also when the blade itself hits nothing
            cut = [] if touched else self.cut_grass(spell)
            if spell.burns:
                self.set_fire([grass.rect for grass in cut], GRASS_FIRE_STEPS)
            if touched and spell.pierces > 0:
                spell.pierces -= 1
                touched = [] # it flies on, unless something else stops it
            if touched or cut or self.obstacle_sprites.touching(spell.body()):
                Effect('smoke_orange', spell.rect.center, self.visible_sprites)
                spell.kill()

    def dodge_hits(self):
        """With the upgrade, a dodge hurts the monsters it goes through."""
        player = self.player
        if not player.dodge_hit or not player.dodging():
            return
        for enemy in self.enemy_sprites.sprites():
            if enemy.hitbox.colliderect(player.hitbox):
                self.hit_enemy(enemy, player.dodge_hit, ('dodge', player.dodge_time), player.hitbox.center, sneak = 1, own = False)

    def trample(self):
        """A charging monster also hurts the others in its way."""
        for charger in [enemy for enemy in self.enemy_sprites if enemy.charge_way]:
            area = charger.hitbox.inflate(CHARGE_WIDTH, CHARGE_WIDTH)
            for enemy in self.enemy_sprites.sprites():
                if enemy is not charger and not enemy.boss and area.colliderect(enemy.hitbox):
                    # once per charge
                    self.hit_enemy(enemy, charger.stats['damage'], (charger, charger.charge_start), charger.hitbox.center, sneak = 1, own = False)

    def thorn_hits(self):
        attackers, self.player.attackers = self.player.attackers, []
        for enemy in attackers:
            if self.player.thorns and enemy.alive():
                self.hit_enemy(enemy, self.player.thorns, object(), self.player.hitbox.center, sneak = 1, own = False)

    def slam_enemies(self):
        for enemy in self.enemy_sprites.sprites():
            if enemy.slammed:
                enemy.slammed = False
                self.slams += 1
                Effect('smoke2', enemy.hitbox.center, self.visible_sprites)
                self.hit_enemy(enemy, WALL_DAMAGE, object(), enemy.hitbox.center, push = 0, sneak = 1, own = False)

    def burn_enemies(self):
        for enemy in self.enemy_sprites.sprites():
            if enemy.burns_now():
                Effect('flame/frames', enemy.rect.center, self.visible_sprites, 0.4)
                self.hit_enemy(enemy, BURN_DAMAGE, object(), enemy.hitbox.center, push = 0, sneak = 1) # fire surprises nobody

    def thunder_hits(self):
        if not self.player.thunder:
            return
        self.player.thunder = False
        strike = object() # marks the hits as one attack
        reach = THUNDER_RANGE * (RAIN_THUNDER if self.rain else 1) * self.player.spell_reach
        me = pygame.math.Vector2(self.player.hitbox.center)
        struck = [enemy for enemy in self.enemy_sprites if me.distance_to(enemy.hitbox.center) <= reach]
        for enemy in struck: # those it jumps to are added at the end, and may pass it on in turn
            if enemy.chilled():
                for other in self.enemy_sprites:
                    if other not in struck and enemy.pos.distance_to(other.pos) <= THUNDER_JUMP:
                        struck.append(other)
                        Bolt(enemy.rect.center, other.rect.center, [self.visible_sprites])
        self.best_thunder = max(self.best_thunder, len(struck))
        for enemy in struck:
            Effect('thunder', enemy.rect.center, self.visible_sprites, 0.3)
            enemy.interrupt()
            self.hit_enemy(enemy, THUNDER_DAMAGE, strike, me)

    def frost_hits(self):
        if not self.player.frost:
            return
        self.player.frost = False
        me = pygame.math.Vector2(self.player.hitbox.center)
        for enemy in self.enemy_sprites:
            if me.distance_to(enemy.hitbox.center) <= FROST_RANGE * self.player.spell_reach:
                enemy.chill()
        for flame in self.flame_sprites.sprites():
            if me.distance_to(flame.pos) <= FROST_RANGE * self.player.spell_reach:
                Effect('smoke', flame.rect.center, self.visible_sprites)
                flame.kill()

    def flame_hits(self):
        for flame in self.flame_sprites:
            if flame.hitbox.colliderect(self.player.hitbox):
                if self.player.dodging():
                    self.player.avoid()
                    continue # rolls right through it
                if self.player.take_damage(flame.damage):
                    self.player.remember_hit(flame.thrower, self.player.pos - flame.direction * 100)
                    if flame.chills:
                        self.player.chilled_until = gameclock.now() + CHILL_TIME
                    Effect(flame.effect, self.player.rect.center, self.visible_sprites)
                flame.kill()
            elif self.obstacle_sprites.touching(flame.hitbox):
                Effect('smoke_orange', flame.rect.center, self.visible_sprites)
                flame.kill()
