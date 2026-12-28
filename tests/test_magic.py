from helpers import *
from tile import Tile
from level import Level
from magic import Fireball, MonsterFlame
from particles import Bolt

class Magic(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def cast(self, key):
        self.hold(key)
        self.frames()
        self.hold()

    def test_fireball_hits_one_target_once(self):
        enemy = self.monster('squid', 200, speed = 0)
        enemy.ignite = lambda: None # burning is tested elsewhere
        self.player.facing = 'right'
        self.cast(pygame.K_e)
        self.frames(60)
        self.assertEqual(enemy.stats['health'] - enemy.health, FIREBALL_DAMAGE)
        self.assertGreater(enemy.hitbox.centerx, self.player.hitbox.centerx + 200)
        self.assertEqual(len(self.player.spell_sprites), 0)

    def test_fireball_burns_grass_and_stops(self):
        grass, behind = [g for g in self.level.grass_sprites][:2]
        x, y = self.player.rect.center
        for tile, dx in ((grass, 120), (behind, 250)):
            tile.rect.center = (x + dx, y)
        self.player.facing = 'right'
        self.cast(pygame.K_e)
        self.frames(60)
        self.assertFalse(grass.alive())
        self.assertTrue(behind.alive())

    def test_thunder_hits_everything_near_once(self):
        near = [self.monster('squid', 150, speed = 0, attack_radius = 0), self.monster('bamboo', -100, speed = 0, attack_radius = 0)]
        far = self.monster('squid', 300, speed = 0, attack_radius = 0)
        self.hold(pygame.K_f)
        self.frames(FPS)
        self.assertEqual([e.stats['health'] - e.health for e in near], [THUNDER_DAMAGE] * 2)
        self.assertEqual(far.health, far.stats['health'])
        self.assertAlmostEqual(self.player.energy, PLAYER_ENERGY - THUNDER_COST + ENERGY_PER_SECOND, delta = 0.2) # once per press
        self.assertGreater(near[0].pos.x, self.player.pos.x + 150) # pushed away
        self.hold()
        self.frames()
        self.player.energy = THUNDER_COST - 1
        self.cast(pygame.K_f)
        self.assertEqual(near[0].stats['health'] - near[0].health, THUNDER_DAMAGE)

    def test_heal_spell(self):
        self.cast(pygame.K_r)
        self.assertEqual(self.player.energy, PLAYER_ENERGY)
        self.player.health = 50
        self.frames()
        self.cast(pygame.K_r)
        self.assertEqual(self.player.health, 50 + HEAL_AMOUNT * PLAYER_HEALTH)
        self.assertLess(self.player.energy, PLAYER_ENERGY)

    def test_energy_runs_out_and_returns(self):
        self.without_drawing()
        for _ in range(10):
            self.cast(pygame.K_e)
            self.frames()
        self.assertLess(self.player.energy, FIREBALL_COST)
        self.frames(FPS * 20)
        self.assertEqual(self.player.energy, PLAYER_ENERGY)

class DiagonalFire(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def cast(self, *keys):
        self.hold(*keys, pygame.K_e)
        self.frames()
        self.hold()
        spell = self.player.spell_sprites.sprites()[0]
        start = spell.pos.copy()
        self.frames(10)
        return spell.pos - start

    def test_it_flies_the_way_the_player_walks_at_one_speed(self):
        for keys, angle in (((pygame.K_RIGHT,), 0), ((pygame.K_RIGHT, pygame.K_DOWN), 45), ((pygame.K_LEFT, pygame.K_UP), -135)):
            way = self.cast(*keys)
            self.assertAlmostEqual(way.length(), 10 * FIREBALL_SPEED)
            self.assertLess(way.distance_to(pygame.math.Vector2(10 * FIREBALL_SPEED, 0).rotate(angle)), 0.01)
            self.player.spell_sprites.empty()

    def test_standing_still_it_flies_the_way_the_player_faces(self):
        self.player.facing = 'up'
        way = self.cast()
        self.assertAlmostEqual(way.x, 0)
        self.assertLess(way.y, 0)

    def test_it_hits_a_monster_diagonally_away(self):
        squid = self.monster('squid', 160, 160, speed = 0, attack_radius = 0)
        health = squid.health
        self.cast(pygame.K_RIGHT, pygame.K_DOWN)
        self.frames(20)
        self.assertEqual(squid.health, health - FIREBALL_DAMAGE)

class Burning(GameTest):
    def burn(self, name = 'squid'):
        self.open_ground()
        enemy = self.monster(name, 100, speed = 0, attack_radius = 0)
        enemy.alert = True
        self.player.facing = 'right'
        self.player.cast_fireball()
        return enemy, enemy.health

    def test_a_fireball_keeps_hurting_for_a_while(self):
        squid, health = self.burn()
        self.frames(20)
        self.assertEqual(health - squid.health, FIREBALL_DAMAGE)
        self.frames(FPS * 4)
        self.assertEqual(health - squid.health, FIREBALL_DAMAGE + BURN_TIMES * BURN_DAMAGE)
        self.assertFalse(squid.burns_left)

    def test_not_in_the_rain(self):
        self.game.level = Level(5)
        squid, health = self.burn('raccoon')
        self.frames(FPS * 4)
        self.assertEqual(health - squid.health, FIREBALL_DAMAGE)

    def test_a_burn_during_a_swing_does_not_let_it_hit_twice(self):
        self.open_ground()
        raccoon = self.monster('raccoon', 80, speed = 0, attack_radius = 0, charges = False)
        raccoon.alert = True
        health = raccoon.health
        raccoon.ignite()
        raccoon.next_burn = gameclock.now() + 100
        self.swing()
        self.assertEqual(health - raccoon.health, WEAPONS['sword']['damage'] + BURN_DAMAGE)

    def test_a_kill_by_fire_counts(self):
        squid, health = self.burn()
        squid.health = FIREBALL_DAMAGE + 1
        self.frames(FPS * 2)
        self.assertFalse(squid.alive())
        self.assertEqual(self.level.kills, {'squid': 1})
        self.assertGreater(self.level.score, 0)

class ThunderInterrupts(GameTest):
    def prepare(self, squid):
        for _ in range(FPS * 2):
            self.frames()
            if squid.winding_up:
                return
        self.fail('it never attacked')

    def test_it_stops_an_attack_being_prepared(self):
        self.open_ground()
        squid = self.monster('squid', 50, speed = 0, knockback = 0)
        self.prepare(squid)
        self.player.cast_thunder()
        self.frames(FPS * squid.stats['windup'] // 1000 + 5)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.prepare(squid) # and later it tries again
        self.frames(FPS * squid.stats['windup'] // 1000 + 5)
        self.assertLess(self.player.health, PLAYER_HEALTH)

    def test_it_stops_a_charge_but_not_a_boss(self):
        self.game.level = Level(3)
        boss = self.level.boss
        other = next(e for e in self.level.enemy_sprites if e.name == 'raccoon' and not e.boss)
        for raccoon, stopped in ((other, True), (boss, False)):
            raccoon.preparing_charge = True
            self.assertEqual(raccoon.interrupt(), stopped)
            self.assertEqual(raccoon.preparing_charge, not stopped)
        self.assertFalse(other.interrupt()) # nothing to stop

class CheaperSpells(GameTest):
    def test_the_upgrade_lowers_every_cost_and_lasts(self):
        self.assertEqual([self.player.cost(cost) for cost in (FIREBALL_COST, HEAL_COST)], [20, 40])
        self.game.level = self.level.next_round('thrift')
        self.assertIn('Cheaper spells', self.player.upgrades())
        for cast, cost in ((self.player.cast_fireball, 16), (self.player.cast_thunder, 16), (self.player.cast_heal, 32)):
            self.player.health = 1
            self.player.energy = cost - 1
            cast()
            self.assertEqual(self.player.energy, cost - 1)
            self.player.energy = cost
            self.assertTrue(self.player.ready()['Heal' if cost == 32 else 'Fire'])
            cast()
            self.assertEqual(self.player.energy, 0)
        self.assertEqual(highscore.load_progress()['upgrades']['thrift'], 1.25)

    def test_a_save_from_before_it_existed_still_works(self):
        self.level.next_round('luck')
        progress = highscore._read()['progress']
        del progress['upgrades']['thrift']
        highscore.save_progress(progress)
        self.assertEqual(highscore.load_progress()['upgrades']['thrift'], 1)

class ShortOfEnergy(GameTest):
    def test_the_bar_flashes_only_after_a_refused_spell(self):
        self.open_ground()
        def cast(key):
            self.hold(key)
            self.frames(2)
            self.hold()
            self.frames()
            return self.player.short_of_energy(), self.game.screen.get_at((9, 40))[:3] == (255, 215, 94)
        self.assertEqual(cast(pygame.K_e), (False, False))
        self.assertEqual(cast(pygame.K_r), (False, False)) # nothing to heal is no refusal
        self.player.energy = 0
        for key in (pygame.K_e, pygame.K_f):
            self.assertEqual(cast(key), (True, True))
            self.frames(FPS)
            self.assertFalse(self.player.short_of_energy())

class Flames(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def throw(self, dx = 200, **stats):
        spirit = self.monster('spirit', dx, speed = 0, **stats)
        for _ in range(FPS * 2):
            self.frames()
            if self.level.flame_sprites:
                spirit.stats['cooldown'] = 99999 # only one
                return spirit
        self.fail('nothing was thrown')

    def test_standing_still_gets_burned_once(self):
        spirit = self.throw()
        self.assertEqual(self.player.health, PLAYER_HEALTH) # the throw itself does no harm
        self.frames(FPS)
        self.assertEqual(self.player.health, PLAYER_HEALTH - spirit.stats['damage'])
        self.assertFalse(self.level.flame_sprites)

    def test_stepping_aside_avoids_it(self):
        self.throw()
        self.hold(pygame.K_UP)
        self.frames(FPS)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

    def test_dodging_passes_through(self):
        self.throw()
        flame = next(iter(self.level.flame_sprites))
        while flame.rect.centerx - self.player.rect.centerx > 60:
            self.frames()
        self.hold(pygame.K_RIGHT, pygame.K_LSHIFT)
        self.frames(12)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.assertTrue(flame.alive())

    def test_scenery_stops_it(self):
        self.throw()
        x, y = self.player.hitbox.center
        Tile((x + 60, y - 32), [self.level.obstacle_sprites], 'invisible')
        self.frames(FPS)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.assertFalse(self.level.flame_sprites)

    def near(self, distance):
        """Wait until the flame is that near the player."""
        flame = next(iter(self.level.flame_sprites))
        while flame.rect.centerx - self.player.rect.centerx > distance:
            self.frames()
        return flame

    def test_a_swing_just_in_time_sends_it_back(self):
        spirit = self.throw()
        health = spirit.health
        self.near(100)
        self.swing()
        self.assertEqual(self.player.returned_flames, 1)
        self.frames(30)
        self.assertEqual(spirit.health, health - RETURN_DAMAGE)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.assertEqual(self.player.spells_cast, 0)
        self.assertFalse(self.player.spell_sprites)

    def test_a_swing_too_early_or_the_other_way_does_not(self):
        for distance, facing in ((190, 'right'), (100, 'left')):
            self.player.hurt_time = None
            self.player.health = PLAYER_HEALTH
            spirit = self.throw()
            self.near(distance)
            self.swing(facing)
            self.frames(30)
            self.assertEqual(self.player.returned_flames, 0)
            self.assertLess(self.player.health, PLAYER_HEALTH)
            spirit.kill()

class Frost(GameTest):
    def test_monsters_near_the_player_are_slow_for_a_while(self):
        self.open_ground()
        near = self.monster('squid', 190, notice_radius = 0)
        far = self.monster('bamboo', 0, FROST_RANGE + 60, notice_radius = 0)
        self.hold(pygame.K_v)
        self.frames()
        self.hold()
        self.assertTrue(near.chilled())
        self.assertFalse(far.chilled())
        self.assertEqual(near.pace(), FROST_PACE)
        self.assertLess(self.player.energy, PLAYER_ENERGY - FROST_COST + 1)
        self.assertEqual(near.health, near.stats['health'])
        self.frames(FPS * FROST_TIME // 1000 + 1)
        self.assertEqual(near.pace(), 1)

    def test_it_makes_them_walk_slower(self):
        def walked(chilled):
            self.game.level = Level()
            self.open_ground()
            squid = self.monster('squid', 340)
            squid.alert = True
            if chilled:
                squid.chill()
            before = squid.pos.x
            self.frames(30)
            return before - squid.pos.x
        self.assertAlmostEqual(walked(True), walked(False) * FROST_PACE, delta = 4)

    def test_a_boss_recovers_sooner(self):
        self.game.level = Level(3)
        self.level.boss.chill()
        self.frames(FPS * FROST_TIME // 2000 + 1)
        self.assertFalse(self.level.boss.chilled())

class SpellReach(GameTest):
    def test_the_upgrade_counts_for_all_three(self):
        self.open_ground()
        enemies = [self.monster('squid', THUNDER_RANGE + 20, speed = 0, attack_radius = 0), self.monster('bamboo', 0, FROST_RANGE + 20, speed = 0, attack_radius = 0)]
        def cast():
            self.player.energy = PLAYER_ENERGY
            self.player.spell_sprites.empty()
            self.player.cast_thunder(), self.player.cast_frost(), self.player.cast_fireball()
            self.level.thunder_hits(), self.level.frost_hits()
            return enemies[0].health < enemies[0].stats['health'], enemies[1].chilled(), next(iter(self.player.spell_sprites)).reach
        self.assertEqual(cast(), (False, False, FIREBALL_RANGE))
        self.player.spell_reach += UPGRADES['spell_reach'][1]
        self.assertEqual(cast(), (True, True, FIREBALL_RANGE * 1.2))

class Melting(GameTest):
    def test_fire_does_more_to_a_slowed_monster_and_thaws_it(self):
        self.open_ground()
        for frosted, damage in ((False, FIREBALL_DAMAGE), (True, round(FIREBALL_DAMAGE * MELT_DAMAGE))):
            enemy = self.monster('raccoon', 200, speed = 0)
            enemy.alert = True
            enemy.charge_start = gameclock.now()
            if frosted:
                enemy.chill()
            self.player.facing = 'right'
            self.player.energy = self.player.max_energy
            self.player.cast_fireball()
            while enemy.health == enemy.stats['health']:
                self.frames()
            self.assertEqual(enemy.stats['health'] - enemy.health, damage)
            self.assertFalse(enemy.chilled())
            enemy.kill()

class BurningIsNoSurprise(GameTest):
    def test_fire_on_a_monster_that_lost_the_player_does_normal_damage(self):
        self.open_ground()
        squid = self.monster('squid', 5000, speed = 0)
        squid.ignite()
        self.assertFalse(squid.alert)
        self.frames(FPS * 3)
        self.assertEqual(squid.burns_left, 0)
        self.assertEqual(squid.stats['health'] - squid.health, BURN_TIMES * BURN_DAMAGE)
        self.assertEqual(self.player.sneak_attacks, 0)

    def test_a_fireball_from_far_away_is_one_surprise(self):
        self.open_ground()
        squid = self.monster('squid', 400, speed = 0, notice_radius = 100, health = 500)
        squid.health = 500
        self.player.facing = 'right'
        self.player.cast_fireball()
        self.frames(FPS * 4)
        self.assertEqual(500 - squid.health, FIREBALL_DAMAGE * SNEAK_DAMAGE + BURN_TIMES * BURN_DAMAGE)
        self.assertEqual(self.player.sneak_attacks, 1)

class FrostPutsOutFlames(GameTest):
    def flame(self, spirit, dx):
        flame = MonsterFlame(spirit, self.player.hitbox.center, [self.level.visible_sprites, self.level.flame_sprites])
        flame.pos.update(self.player.pos.x + dx, self.player.pos.y)
        return flame

    def test_those_near_go_out_and_do_no_harm(self):
        self.open_ground()
        spirit = self.monster('spirit', 5000, speed = 0)
        near, far = self.flame(spirit, FROST_RANGE - 60), self.flame(spirit, FROST_RANGE + 100)
        own = Fireball(self.player, [self.level.visible_sprites, self.player.spell_sprites])
        self.hold(pygame.K_v)
        self.frames()
        self.hold()
        self.assertEqual((near.alive(), far.alive(), own.alive()), (False, True, True))
        far.kill()
        self.frames(FPS)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

    def test_not_without_energy(self):
        self.open_ground()
        flame = self.flame(self.monster('spirit', 5000, speed = 0), FROST_RANGE - 60)
        self.player.energy = 0
        self.hold(pygame.K_v)
        self.frames()
        self.assertTrue(flame.alive())

class ThunderJumps(GameTest):
    def strike(self, *slowed):
        """Which of three monsters in a row, each further away, thunder hits."""
        self.open_ground()
        row = [self.monster(name, dx, speed = 0, attack_radius = 0, notice_radius = 0, health = 500)
               for name, dx in (('squid', 150), ('bamboo', 290), ('squid', 430))]
        for number, enemy in enumerate(row):
            enemy.health, enemy.alert = 500, True
            if number in slowed:
                enemy.chill()
        self.player.cast_thunder()
        self.level.thunder_hits()
        bolts = [sprite for sprite in self.level.visible_sprites if isinstance(sprite, Bolt)]
        self.assertEqual(len(bolts), max(0, sum(enemy.health < 500 for enemy in row) - 1))
        return [500 - enemy.health for enemy in row]

    def test_only_near_ones_are_hit_without_frost(self):
        self.assertEqual(self.strike(), [THUNDER_DAMAGE, 0, 0])

    def test_it_jumps_from_a_slowed_one(self):
        self.assertEqual(self.strike(0), [THUNDER_DAMAGE] * 2 + [0])

    def test_it_jumps_on_and_each_is_hit_once(self):
        self.assertEqual(self.strike(0, 1, 2), [THUNDER_DAMAGE] * 3)
        self.assertEqual(self.level.best_thunder, 3)

    def test_two_on_the_same_spot(self):
        bolt = Bolt((5, 5), (5, 5), [self.level.visible_sprites])
        self.assertEqual(bolt.rect.center, (5, 5))

    def test_the_lightning_fades_away(self):
        self.strike(0)
        self.frames(FPS)
        self.assertFalse([sprite for sprite in self.level.visible_sprites if isinstance(sprite, Bolt)])

class PiercingFire(GameTest):
    def hit(self, pierce):
        """How many of three monsters in a row a fireball hits, and what is left of it."""
        self.open_ground()
        self.player.pierce = pierce
        row = [self.monster(name, dx, speed = 0, attack_radius = 0, knockback = 0, health = 500)
               for name, dx in (('squid', 110), ('squid', 220), ('squid', 330))]
        for squid in row:
            squid.health, squid.alert, squid.ignite = 500, True, lambda: None
        self.player.facing = 'right'
        self.player.cast_fireball()
        self.frames(FPS)
        self.assertFalse(self.player.spell_sprites)
        return [500 - squid.health for squid in row]

    def test_it_stops_at_the_first_without_the_upgrade(self):
        self.assertEqual(self.hit(0), [FIREBALL_DAMAGE, 0, 0])

    def test_it_goes_through_as_many_as_were_chosen_and_hits_each_once(self):
        self.assertEqual(self.hit(1), [FIREBALL_DAMAGE] * 2 + [0])

    def test_scenery_still_stops_it(self):
        self.open_ground()
        self.player.pierce = 5
        Tile((self.player.rect.right + 60, self.player.rect.top), [self.level.obstacle_sprites], 'invisible')
        self.player.facing = 'right'
        self.player.cast_fireball()
        self.frames(20)
        self.assertFalse(self.player.spell_sprites)

if __name__ == '__main__':
    unittest.main()
