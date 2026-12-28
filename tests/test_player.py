from unittest import mock
from helpers import *
from particles import Ghost
import controls
from tile import Tile
from level import Level
from magic import MonsterFlame
from pickup import EnergyStar, HealingLeaf, PowerStar, ShieldStar

class Movement(GameTest):
    def test_diagonals_are_even(self):
        self.open_ground()
        moved = set()
        for keys in ((pygame.K_UP, pygame.K_LEFT), (pygame.K_UP, pygame.K_RIGHT),
                     (pygame.K_DOWN, pygame.K_LEFT), (pygame.K_DOWN, pygame.K_RIGHT)):
            self.put(self.player, 1800, 1600)
            self.hold(*keys)
            self.frames(60)
            moved |= {abs(self.player.hitbox.centerx - 1800), abs(self.player.hitbox.centery - 1600)}
        self.assertEqual(len(moved), 1)

    def test_wasd_matches_arrows(self):
        self.open_ground()
        for arrow, letter in ((pygame.K_UP, pygame.K_w), (pygame.K_DOWN, pygame.K_s),
                              (pygame.K_LEFT, pygame.K_a), (pygame.K_RIGHT, pygame.K_d)):
            ends = []
            for key in (arrow, letter):
                self.put(self.player, 1800, 1600)
                self.hold(key)
                self.frames(10)
                ends.append(self.player.hitbox.center)
            self.assertEqual(*ends)
            self.assertNotEqual(ends[0], (1800, 1600))

    def test_player_fits_through_a_one_tile_gap(self):
        self.open_ground()
        for side in (-1, 1):
            Tile((1800 - 32 + side * TILESIZE, 1600), [self.level.obstacle_sprites], 'invisible')
        for off in (-8, 0, 8):
            self.put(self.player, 1800 + off, 1540)
            self.hold(pygame.K_DOWN)
            self.frames(40)
            self.assertGreater(self.player.hitbox.centery, 1690, off)

    def test_player_never_enters_obstacles(self):
        self.without_drawing()
        self.player.take_damage = lambda amount: False
        for _ in range(60):
            self.hold(random.choice((pygame.K_UP, pygame.K_DOWN)), random.choice((pygame.K_LEFT, pygame.K_RIGHT)))
            self.frames(20)
            self.assertEqual(self.level.obstacle_sprites.touching(self.player.hitbox), [])

class Combat(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def test_each_weapon_hits_once_per_swing(self):
        for name, weapon in WEAPONS.items():
            enemy = self.monster('squid', 60, 16, speed = 0, knockback = 0, attack_radius = 0)
            enemy.health = 1000
            self.player.weapon_name = name
            self.player.streak = 0 # no finishing blow
            self.swing()
            self.assertEqual(1000 - enemy.health, weapon['damage'], name)
            self.put(enemy, 30000, 30000)

    def test_empty_image_corners_are_not_hit(self):
        enemy = self.monster('raccoon', 0, speed = 0, attack_radius = 0, notice_radius = 0)
        # the weapon only overlaps the transparent corner of the raccoon's image
        self.put(enemy, self.player.rect.right + 44 + 112, self.player.rect.centery + 16 + 112)
        self.frames()
        self.player.facing = 'right'
        self.player.start_attack()
        self.assertTrue(self.player.weapon.rect.colliderect(enemy.rect))
        self.frames(5)
        self.assertEqual(enemy.health, MONSTERS['raccoon']['health'])

    def test_monsters_touching_the_player_can_be_hit(self):
        for facing, spots in {'left': ((-34, -34), (-34, 34)), 'right': ((34, -34), (34, 34)),
                              'up': ((-34, -34), (34, -34)), 'down': ((-34, 34), (34, 34))}.items():
            for dx, dy in spots:
                enemy = self.monster('bamboo', dx, dy, speed = 0, attack_radius = 0, notice_radius = 0)
                self.swing(facing)
                self.assertLess(enemy.health, MONSTERS['bamboo']['health'], (facing, dx, dy))
                self.put(enemy, 30000, 30000)

    def test_swings_do_not_hit_behind(self):
        enemy = self.monster('bamboo', -70, 0, speed = 0, attack_radius = 0, notice_radius = 0)
        self.swing('right')
        self.assertEqual(enemy.health, MONSTERS['bamboo']['health'])

    def test_kill_scores_and_removes_monster(self):
        enemy = self.monster('squid', 60, 16, speed = 0)
        enemy.health = 1
        self.swing()
        self.assertFalse(enemy.alive())
        self.assertEqual(self.level.score, MONSTERS['squid']['score'])

    def test_knockback_pushes_away(self):
        enemy = self.monster('squid', 60, 16, speed = 0)
        x = enemy.hitbox.centerx
        self.swing()
        self.assertGreater(enemy.hitbox.centerx, x + 30)

    def test_monster_attacks_on_cooldown(self):
        self.monster('squid', 0)
        self.frames(FPS * 3)
        self.assertEqual(PLAYER_HEALTH - self.player.health, 3 * MONSTERS['squid']['damage'])

    def test_attacks_give_a_warning_and_can_be_avoided(self):
        enemy = self.monster('raccoon', 60, speed = 0)
        self.frames(20)
        self.assertTrue(enemy.winding_up)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.put(self.player, self.player.hitbox.centerx - 200, self.player.hitbox.centery)
        self.frames(60)
        self.assertFalse(enemy.winding_up)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

    def test_monsters_cannot_strike_through_walls(self):
        self.without_drawing()
        x, y = self.player.hitbox.center
        for i in range(-2, 3):
            Tile((x + 34, y - 32 + i * TILESIZE), [self.level.obstacle_sprites], 'invisible')
        enemy = self.monster('raccoon', 130, speed = 0, attack_radius = 140)
        enemy.alert = True
        self.frames(FPS * 3)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.level.obstacle_sprites.empty() # the same spot is dangerous without the wall
        self.frames(FPS * 3)
        self.assertLess(self.player.health, PLAYER_HEALTH)

    def test_grass_can_be_cut(self):
        grass = next(iter(self.level.grass_sprites))
        self.put(self.player, grass.rect.left - 30, grass.rect.centery - 16)
        self.swing()
        self.assertFalse(grass.alive())

class WeaponChoice(GameTest):
    def test_number_keys_choose_even_during_a_swing(self):
        self.open_ground()
        for key, name in ((pygame.K_3, 'axe'), (pygame.K_KP5, 'sai'), (pygame.K_1, 'sword')):
            self.game.handle_key(key)
            self.frames()
            self.assertEqual(self.player.weapon_name, name)
        self.player.start_attack()
        self.game.handle_key(pygame.K_2)
        self.frames(5)
        self.assertEqual(self.player.weapon_name, 'sword') # the swing finishes first
        self.frames(FPS)
        self.assertEqual(self.player.weapon_name, 'lance')
        self.hold(pygame.K_q)
        self.frames(5)
        self.assertEqual(self.player.weapon_name, 'axe') # once per press

class Finisher(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()
        self.enemy = self.monster('squid', 60, 16, speed = 0, knockback = 0, attack_radius = 0)
        self.enemy.health = 10000

    def damage(self):
        before = self.enemy.health
        self.swing()
        return before - self.enemy.health

    def test_every_third_hit_in_a_row_does_more(self):
        self.player.weapon_name = 'lance'
        normal, more = WEAPONS['lance']['damage'], round(WEAPONS['lance']['damage'] * FINISHER_DAMAGE)
        self.assertEqual([self.damage() for _ in range(7)], [normal, normal, more, normal, normal, more, normal])

    def test_a_miss_or_a_pause_matters_only_when_long(self):
        self.without_drawing()
        normal = WEAPONS['sword']['damage']
        self.damage(), self.damage()
        self.swing('left') # misses, but quickly
        self.assertGreater(self.damage(), normal)
        self.damage(), self.damage()
        self.frames(FPS * FINISHER_TIME // 1000)
        self.assertEqual(self.damage(), normal)

    def test_hitting_two_at_once_counts_as_one_hit(self):
        other = self.monster('bamboo', 60, 20, speed = 0, knockback = 0, attack_radius = 0)
        other.health = 10000
        self.damage()
        self.assertEqual(self.player.streak, 1)

class Balance(GameTest):
    def test_shorter_weapons_deal_more_damage_per_second(self):
        def reach(name):
            self.player.weapon_name = name
            self.player.facing = 'right'
            self.player.start_attack()
            edge = self.player.weapon.swing.rect.right
            self.player.end_attack()
            return edge
        rate = {name: w['damage'] / (ATTACK_TIME + w['cooldown']) for name, w in WEAPONS.items()}
        for a in WEAPONS:
            for b in WEAPONS:
                if reach(a) < reach(b):
                    self.assertGreater(rate[a], rate[b], (a, b))
        self.assertLess(max(rate.values()), min(rate.values()) * 1.3) # none is a bad choice

class Dodging(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def test_dodge_is_fast_safe_and_limited(self):
        x = self.player.hitbox.centerx
        self.hold(pygame.K_RIGHT, pygame.K_LSHIFT)
        self.frames(2)
        self.assertFalse(self.player.take_damage(10))
        self.frames(10)
        self.assertGreater(self.player.hitbox.centerx - x, 130)
        self.frames(5)
        self.assertFalse(self.player.dodging())
        # holding the key, or pressing it again too soon, does nothing
        self.hold(pygame.K_RIGHT)
        self.frames()
        self.hold(pygame.K_RIGHT, pygame.K_LSHIFT)
        self.frames()
        self.assertFalse(self.player.dodging())
        self.assertTrue(self.player.take_damage(10))

    def test_dodging_an_attack_gives_energy_once(self):
        self.player.energy = 10
        self.assertTrue(self.player.take_damage(1))
        self.player.dodge()
        self.assertEqual(self.player.energy, 10) # nothing avoided yet
        self.assertFalse(self.player.take_damage(10))
        self.assertFalse(self.player.take_damage(10))
        self.assertEqual(self.player.energy, 10 + PERFECT_DODGE_ENERGY)

    def test_rolling_through_a_flame_counts(self):
        spirit = self.monster('spirit', 200)
        MonsterFlame(spirit, self.player.hitbox.center, [self.level.visible_sprites, self.level.flame_sprites]).pos.update(self.player.hitbox.center)
        self.level.flame_sprites.sprites()[0].rect.center = self.player.hitbox.center
        self.player.energy = 0
        self.player.dodge()
        self.level.flame_hits()
        self.level.flame_hits()
        self.assertEqual(self.player.energy, PERFECT_DODGE_ENERGY)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

    def test_dodge_interrupts_a_swing(self):
        self.player.facing = 'left'
        self.player.start_attack()
        x = self.player.hitbox.centerx
        self.hold(pygame.K_LSHIFT)
        self.frames(5)
        self.assertIsNone(self.player.weapon)
        self.assertLess(self.player.hitbox.centerx, x)

    def test_dodging_does_not_pass_through_walls(self):
        x, y = self.player.hitbox.center
        Tile((x + 60, y - 32), [self.level.obstacle_sprites], 'invisible')
        self.hold(pygame.K_RIGHT, pygame.K_LSHIFT)
        self.frames(15)
        self.assertLessEqual(self.player.hitbox.right, x + 60)

class EarlyPresses(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def tap(self, key):
        self.hold(key)
        self.frames()
        self.hold()

    def test_a_tap_just_before_a_swing_ends_starts_the_next(self):
        self.tap(pygame.K_SPACE)
        self.frames(18)
        first = self.player.attack_time
        self.tap(pygame.K_SPACE)
        self.frames(8)
        self.assertGreater(self.player.attack_time, first)
        second = self.player.attack_time
        self.frames(60)
        self.assertEqual(self.player.attack_time, second) # once only

    def test_a_tap_long_before_the_end_is_forgotten(self):
        self.tap(pygame.K_SPACE)
        self.frames(2)
        first = self.player.attack_time
        self.tap(pygame.K_SPACE)
        self.frames(60)
        self.assertEqual(self.player.attack_time, first)

    def test_a_spell_and_a_dodge_wait_too(self):
        self.tap(pygame.K_SPACE)
        self.frames(18)
        self.tap(pygame.K_e)
        self.assertEqual(self.player.spells_cast, 0)
        self.frames(10)
        self.assertEqual(self.player.spells_cast, 1)
        self.tap(pygame.K_LSHIFT)
        first = self.player.dodge_time
        self.frames(33) # the next is allowed after 42
        self.tap(pygame.K_LSHIFT)
        self.assertEqual(self.player.dodge_time, first)
        self.frames(12)
        self.assertGreater(self.player.dodge_time, first)

    def test_the_button_that_chose_an_upgrade_does_nothing_in_the_new_round(self):
        for key in (pygame.K_e, pygame.K_LSHIFT):
            self.hold(key)
            self.game.level = self.level.next_round('strength')
            self.frames(5)
            self.assertEqual(self.player.spells_cast, 0)
            self.assertFalse(self.player.dodging())
        self.hold()
        self.frames()
        self.hold(pygame.K_e)
        self.frames()
        self.assertEqual(self.player.spells_cast, 1)

class DashStrike(GameTest):
    def test_a_swing_right_after_a_dodge_does_more(self):
        self.open_ground()
        for wait, factor in ((13, DASH_STRIKE_DAMAGE), (40, 1)):
            self.player.streak = 0
            self.hold(pygame.K_LSHIFT)
            self.frames()
            self.hold()
            self.frames(wait)
            self.assertFalse(self.player.dodging())
            squid = self.monster('squid', 60, speed = 0, attack_radius = 0)
            squid.alert = True
            health = squid.health
            self.swing()
            self.assertEqual(health - squid.health, round(WEAPONS['sword']['damage'] * factor))
            squid.kill()
            self.frames(60)

    def test_the_first_swing_of_a_game_is_a_normal_one(self):
        self.player.start_attack()
        self.assertFalse(self.player.dash_strike)

class WeaponTraits(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def target(self, weapon, alert = True, **stats):
        self.player.weapon_name = weapon
        self.player.streak = 0
        enemy = self.monster('raccoon', 80, speed = 0, attack_radius = 0, charges = False, **stats)
        enemy.alert = alert
        enemy.recent_hits.clear() # the clock may not have moved since the last weapon
        return enemy

    def test_every_weapon_has_one(self):
        self.assertEqual(set(WEAPON_TRAITS), set(WEAPONS))

    def test_the_sai_gives_energy_once_per_swing_that_hits(self):
        for weapon, gain in (('sai', 2), ('sword', 0)):
            self.player.energy = 10
            enemy = self.target(weapon)
            with mock.patch.object(self.player, 'gain_energy', wraps = self.player.gain_energy) as gained:
                self.swing()
            self.assertEqual(sum(call.args[0] for call in gained.call_args_list if call.args[0] == 2), gain)
            self.put(enemy, 20000, 20000)

    def test_the_axe_interrupts(self):
        for weapon in ('axe', 'sword'):
            enemy = self.target(weapon)
            enemy.winding_up = True
            self.player.facing = 'right'
            self.player.start_attack()
            self.level.player_attack()
            self.assertEqual(enemy.winding_up, weapon != 'axe')
            self.player.end_attack()
            self.put(enemy, 20000, 20000)

    def test_the_lance_pushes_further(self):
        pushes = {}
        for weapon in ('lance', 'sword'):
            enemy = self.target(weapon)
            self.player.facing = 'right'
            self.player.start_attack()
            self.level.player_attack()
            pushes[weapon] = enemy.knockback.length()
            self.player.end_attack()
            self.put(enemy, 20000, 20000)
        self.assertAlmostEqual(pushes['lance'], pushes['sword'] * WEAPONS['lance']['push'])

    def test_the_rapier_is_best_when_unnoticed(self):
        for weapon, factor in (('rapier', 3), ('sword', SNEAK_DAMAGE)):
            enemy = self.target(weapon, False)
            health = enemy.health
            self.player.facing = 'right'
            self.player.start_attack()
            self.level.player_attack()
            self.assertEqual(health - enemy.health, WEAPONS[weapon]['damage'] * factor)
            self.player.end_attack()
            self.put(enemy, 20000, 20000)

    def test_the_sword_has_longer_to_hit_flames_back(self):
        for weapon in ('sword', 'lance'):
            self.player.weapon_name = weapon
            self.player.facing = 'right'
            spirit = self.monster('spirit', 300, speed = 0, attack_radius = 0)
            self.player.start_attack()
            self.player.attack_time -= 200
            flame = MonsterFlame(spirit, self.player.hitbox.center, [self.level.visible_sprites, self.level.flame_sprites])
            flame.rect.center = self.player.weapon.rect.center
            self.level.return_flames()
            self.assertEqual(flame.alive(), weapon != 'sword')
            flame.kill()
            self.player.end_attack()

class Sneaking(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def hit(self, enemy):
        before = enemy.health
        self.level.hit_enemy(enemy, 20, object(), (0, 0))
        return before - enemy.health

    def test_only_the_first_hit_on_one_that_has_not_noticed_does_more(self):
        squid = self.monster('squid', 1000)
        self.frames(5)
        self.assertEqual(self.hit(squid), 20 * SNEAK_DAMAGE)
        self.assertEqual(self.hit(squid), 20)

    def test_one_that_sees_the_player_takes_normal_damage(self):
        for name, distance in (('squid', 300), ('spirit', 200), ('squid', 50)): # the last two are already in reach
            enemy = self.monster(name, distance)
            self.frames(2)
            self.assertTrue(enemy.alert)
            self.assertEqual(self.hit(enemy), 20)

    def test_a_boss_is_never_surprised(self):
        self.game.level = Level(3)
        self.assertEqual(self.hit(self.level.boss), 20)

class Healing(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def test_killed_monster_drops_a_leaf(self):
        enemy = self.monster('squid', 60, 16, speed = 0, drop = 1)
        enemy.health = 1
        self.swing()
        self.assertEqual(len(self.level.pickup_sprites), 1)

    def test_leaf_heals_only_when_hurt(self):
        leaf = HealingLeaf(self.player.hitbox.center, [self.level.visible_sprites, self.level.pickup_sprites])
        self.frames(5)
        self.assertTrue(leaf.alive())
        self.player.health = PLAYER_HEALTH - 10
        self.frames(5)
        self.assertFalse(leaf.alive())
        self.assertEqual(self.player.health, PLAYER_HEALTH)

class DeathIsFinal(GameTest):
    def test_healing_cannot_undo_death(self):
        self.open_ground()
        self.player.health = 0
        HealingLeaf(self.player.hitbox.center, [self.level.visible_sprites, self.level.pickup_sprites])
        self.level.collect_pickups()
        self.game.level.player.heal(50)
        self.assertEqual(self.player.health, 0)
        self.assertTrue(self.level.lost())

class HealingScales(GameTest):
    def test_healing_grows_with_full_health(self):
        self.open_ground()
        self.player.max_health = 200
        self.player.health = 50
        HealingLeaf(self.player.hitbox.center, [self.level.visible_sprites, self.level.pickup_sprites])
        self.frames()
        self.assertEqual(self.player.health, 100)
        self.player.cast_heal()
        self.assertEqual(self.player.health, 140)

class BetterHealing(GameTest):
    def test_leaves_and_the_spell_give_more(self):
        self.game.level = self.level.next_round('mending')
        for heal, share in ((lambda: HealingLeaf((0, 0), []).give(self.player), LEAF_HEALING), (self.player.cast_heal, HEAL_AMOUNT)):
            self.player.health = 1
            heal()
            self.assertEqual(self.player.health, 1 + round(PLAYER_HEALTH * share * 1.4))
        self.assertIn('Healing +40%', self.player.upgrades())

class Shield(GameTest):
    def test_it_stops_one_hit_which_does_not_count(self):
        self.open_ground()
        ShieldStar(self.player.hitbox.center, [self.level.visible_sprites, self.level.pickup_sprites])
        with mock.patch.object(self.level.ui, 'shield_ring', wraps = self.level.ui.shield_ring) as ring:
            self.frames(2)
            ring.assert_called_once()
        self.assertTrue(self.player.shield)
        self.assertFalse(self.player.take_damage(30))
        self.assertEqual((self.player.health, self.player.hits_taken, self.player.shield), (PLAYER_HEALTH, 0, False))
        self.assertFalse(self.player.take_damage(30)) # safe for a moment, as after any hit
        self.frames(FPS)
        self.assertTrue(self.player.take_damage(30))
        self.assertEqual(self.player.health, PLAYER_HEALTH - 30)

    def test_a_dodge_does_not_use_it_up(self):
        self.player.shield = True
        self.player.dodge()
        self.player.take_damage(30)
        self.assertTrue(self.player.shield)

    def test_a_second_one_stays_on_the_ground(self):
        self.open_ground()
        self.player.shield = True
        star = ShieldStar(self.player.hitbox.center, [self.level.visible_sprites, self.level.pickup_sprites])
        self.frames(3)
        self.assertTrue(star.alive())

    def test_only_bamboo_leaves_them(self):
        with mock.patch.dict(MONSTERS['bamboo'], drop = 0):
            level = self.game.level = Level()
            level.player.luck = 1000 # certain, unless the chance is zero
            for enemy in level.enemy_sprites.sprites():
                level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        stars = [item for item in level.pickup_sprites if item.kind == 'shield']
        self.assertEqual(len(stars), level.kills['bamboo'])

class Power(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def test_a_star_adds_damage_for_a_while_but_not_while_paused(self):
        self.without_drawing()
        PowerStar(self.player.hitbox.center, [self.level.visible_sprites, self.level.pickup_sprites])
        self.frames()
        self.assertFalse(self.level.pickup_sprites)
        enemy = self.monster('squid', 300, speed = 0)
        enemy.alert = True
        enemy.health = 1000
        def damage():
            before = enemy.health
            self.level.hit_enemy(enemy, 20, object(), (0, 0))
            return before - enemy.health
        self.assertEqual(damage(), 20 * POWER_DAMAGE)
        self.game.handle_key(pygame.K_p)
        self.frames(FPS * POWER_TIME // 1000 + 5)
        self.game.handle_key(pygame.K_p)
        self.assertEqual(damage(), 20 * POWER_DAMAGE)
        self.frames(FPS * POWER_TIME // 1000 + 5)
        self.assertEqual(damage(), 20)

    def test_only_squids_leave_them_and_never_with_a_leaf(self):
        self.player.luck = 1000 # certain, unless the chance is zero
        with mock.patch.dict(MONSTERS['squid'], drop = 0), mock.patch.dict(MONSTERS['bamboo'], drop = 0):
            level = self.game.level = Level()
            level.player.luck = 1000
            for name, expected in (('squid', ['power']), ('bamboo', [])):
                enemy = next(e for e in level.enemy_sprites if e.name == name)
                level.hit_enemy(enemy, 999, object(), (0, 0))
                self.assertEqual([item.kind for item in level.pickup_sprites if item.kind != 'shield'], expected)
                level.pickup_sprites.empty()

class Stars(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def test_a_star_waits_until_energy_is_needed(self):
        EnergyStar(self.player.hitbox.center, [self.level.visible_sprites, self.level.pickup_sprites])
        self.frames(3)
        self.assertEqual(len(self.level.pickup_sprites), 1)
        self.player.energy = 10
        self.level.collect_pickups()
        self.assertEqual(self.player.energy, 10 + STAR_ENERGY * PLAYER_ENERGY)
        self.assertFalse(self.level.pickup_sprites)

    def test_only_spirits_leave_them_and_never_with_a_leaf(self):
        for name, roll, kinds in (('spirit', 0.4, ['star']), ('spirit', 0.1, ['leaf']), ('spirit', 0.9, []), ('squid', 0.4, [])):
            enemy = next(e for e in self.level.enemy_sprites if e.name == name)
            with mock.patch('loot.random', return_value = roll):
                self.level.hit_enemy(enemy, 999, object(), (0, 0))
            self.assertEqual([item.kind for item in self.level.pickup_sprites], kinds, (name, roll))
            self.level.draw() # on the map too
            self.level.pickup_sprites.empty()

class Drifting(GameTest):
    def leaf(self, distance):
        x, y = self.player.hitbox.center
        return HealingLeaf((x + distance, y), [self.level.visible_sprites, self.level.pickup_sprites])

    def test_a_leaf_nearby_comes_only_when_needed(self):
        self.open_ground()
        near, far = self.leaf(PICKUP_PULL - 5), self.leaf(PICKUP_PULL + 5)
        places = near.rect.center, far.rect.center
        self.frames(30)
        self.assertEqual((near.rect.center, far.rect.center), places)
        self.player.health = 10
        self.frames(30)
        self.assertFalse(near.alive())
        self.assertEqual(self.player.health, 10 + PLAYER_HEALTH * LEAF_HEALING)
        self.assertEqual(far.rect.center, places[1])

    def test_nothing_comes_that_would_be_partly_wasted(self):
        x, y = self.player.hitbox.center
        groups = [self.level.visible_sprites, self.level.pickup_sprites]
        for kind, change, partly, fully in ((HealingLeaf, 'health', 90, 75), (EnergyStar, 'energy', 50, 20), (PowerStar, 'power_end', gameclock.now() + 9000, 0)):
            setattr(self.player, change, partly)
            item = kind((x + 80, y), groups)
            self.assertTrue(item.needed(self.player)) # walking over it still works
            self.frames(5)
            self.assertEqual(item.rect.centerx, x + 80, kind)
            setattr(self.player, change, fully)
            self.frames(5)
            self.assertLess(item.rect.centerx, x + 80, kind)
            item.kill()

    def test_it_never_flies_past_the_player(self):
        leaf = self.leaf(0)
        for start in ((3, 0), (-2, 5), (0, 0)):
            x, y = self.player.hitbox.center
            leaf.rect.center = x + start[0], y + start[1]
            leaf.drift(self.player.hitbox.center)
            self.assertEqual(leaf.rect.center, (x, y))
            self.assertEqual(leaf.hitbox.center, (x, y))

class LastWeapon(GameTest):
    def test_one_key_goes_back_and_forth(self):
        def press(key):
            self.game.handle_key(key)
            self.frames(2)
            return self.player.weapon_name
        self.assertEqual(press(pygame.K_x), 'sword') # there is no other yet
        self.assertEqual(press(pygame.K_3), 'axe')
        self.assertEqual(press(pygame.K_3), 'axe')
        self.assertEqual(press(pygame.K_x), 'sword')
        self.assertEqual(press(controls.key_for(controls.RIGHT_STICK, 'playing', self.level)), 'axe')

class Riposte(GameTest):
    def test_the_swing_after_dodging_an_attack_is_a_finishing_blow_once(self):
        self.open_ground()
        self.player.dodge()
        self.player.start_attack()
        self.assertFalse(self.player.finisher) # nothing was dodged
        self.player.end_attack()
        self.frames(FPS)
        self.player.dodge()
        self.player.take_damage(10)
        self.frames(FPS // 2) # too late for a dash strike
        self.player.start_attack()
        self.assertTrue(self.player.finisher)
        self.assertFalse(self.player.dash_strike)
        self.player.end_attack()
        self.player.start_attack()
        self.assertFalse(self.player.finisher)

    def test_not_after_a_while(self):
        self.open_ground()
        self.player.dodge()
        self.player.take_damage(10)
        self.frames(FPS * RIPOSTE_TIME // 1000 + 2)
        self.player.start_attack()
        self.assertFalse(self.player.finisher)

class AxeStuns(GameTest):
    def hit(self, weapon, streak, boss = False):
        self.open_ground()
        enemy = self.monster('raccoon', 90, speed = 0, health = 1000)
        enemy.health, enemy.alert, enemy.boss = 1000, True, boss
        self.player.weapon_name = weapon
        self.player.streak, self.player.streak_time = streak, gameclock.now()
        self.swing()
        self.assertLess(enemy.health, 1000)
        stunned = enemy.stunned()
        self.put(enemy, 20000, 30000)
        return stunned

    def test_only_a_finishing_blow_of_the_axe_and_not_a_boss(self):
        self.assertTrue(self.hit('axe', 2))
        self.assertFalse(self.hit('axe', 0))
        self.assertFalse(self.hit('lance', 2))
        self.assertFalse(self.hit('axe', 2, boss = True))

    def test_it_ends_a_charge(self):
        raccoon = next(e for e in self.level.enemy_sprites if e.name == 'raccoon')
        raccoon.charge_way = pygame.math.Vector2(1, 0)
        raccoon.stun(500)
        self.assertIsNone(raccoon.charge_way)

class SwordWave(GameTest):
    def wave(self, weapon = 'sword', health = PLAYER_HEALTH, streak = 2):
        self.player.weapon_name, self.player.health = weapon, health
        self.player.streak, self.player.streak_time = streak, gameclock.now()
        self.player.facing = 'right'
        self.player.start_attack()
        waves = self.player.spell_sprites.sprites()
        return waves[0] if waves else None

    def test_only_from_a_finishing_blow_of_the_sword_at_full_health(self):
        self.open_ground()
        self.assertIsNone(self.wave('lance'))
        self.assertIsNone(self.wave(health = PLAYER_HEALTH - 1))
        self.assertIsNone(self.wave(streak = 0))
        self.assertIsNotNone(self.wave())
        self.assertEqual(self.player.spells_cast, 0)

    def test_it_hits_a_monster_further_away_but_none_twice(self):
        self.open_ground()
        near, far = self.monster('raccoon', 80, speed = 0, health = 500), self.monster('raccoon', 240, speed = 0, health = 500)
        for enemy in (near, far):
            enemy.health, enemy.alert, enemy.charge_start = 500, True, gameclock.now()
        self.wave()
        self.frames(FPS // 2)
        self.assertEqual(500 - near.health, round(WEAPONS['sword']['damage'] * FINISHER_DAMAGE))
        self.assertEqual(500 - far.health, WAVE_DAMAGE)

class HitsInARow(GameTest):
    def test_it_counts_up_to_the_finishing_blow_and_starts_again(self):
        self.open_ground()
        self.assertEqual(self.player.hits_in_a_row(), 0)
        for hits in (1, 2, 0):
            self.player.end_attack()
            self.frames(5)
            self.player.start_attack()
            self.player.landed()
            self.assertEqual(self.player.hits_in_a_row(), hits)
        self.player.streak = 1
        self.frames(FPS * FINISHER_TIME // 1000 + 2)
        self.assertEqual(self.player.hits_in_a_row(), 0)
        self.player.riposte_end = gameclock.now() + 100
        self.assertEqual(self.player.hits_in_a_row(), FINISHER_HITS - 1)

class ChillLeft(GameTest):
    def test_it_counts_down(self):
        self.assertFalse(self.player.chilled())
        self.player.chilled_until = gameclock.now() + CHILL_TIME
        self.assertEqual(self.player.chill_left(), CHILL_TIME)
        self.assertTrue(self.player.chilled())
        self.frames(FPS * CHILL_TIME // 1000 + 1)
        self.assertEqual(self.player.chill_left(), 0)

class Mouse(GameTest):
    def test_the_buttons_attack_and_dodge(self):
        self.open_ground()
        with mock.patch('pygame.mouse.get_pressed', return_value = (True, False, False)):
            self.frames()
            self.assertTrue(self.player.attacking)
        with mock.patch('pygame.mouse.get_pressed', return_value = (False, False, True)):
            self.frames()
            self.assertTrue(self.player.dodging())

    def test_the_wheel_changes_the_weapon(self):
        wheel = lambda y: self.game.handle_event(pygame.event.Event(pygame.MOUSEWHEEL, y = y))
        names = list(WEAPONS)
        for turn, name in ((-1, names[1]), (1, names[0]), (1, names[-1])):
            wheel(turn)
            self.frames(2)
            self.assertEqual(self.player.weapon_name, name)
        self.game.handle_key(pygame.K_p)
        wheel(1)
        self.assertIsNone(self.player.wanted_weapon)

class Ghosts(GameTest):
    def test_a_dodge_leaves_fading_shapes_that_go_away(self):
        self.open_ground()
        ghosts = lambda: [sprite for sprite in self.level.visible_sprites if isinstance(sprite, Ghost)]
        self.player.dodge()
        self.frames(FPS * DODGE_TIME // 1000)
        self.assertGreater(len(ghosts()), 2)
        self.assertGreater(len({ghost.rect.y for ghost in ghosts()}), 1)
        self.frames(20)
        self.assertEqual(ghosts(), [])

class NoSingleBlow(GameTest):
    def test_one_hit_takes_at_most_half_of_full_health(self):
        self.player.max_health = self.player.health = 200
        for amount, left in ((30, 170), (500, 70), (500, 0)):
            self.player.hurt_time = None
            self.assertTrue(self.player.take_damage(amount))
            self.assertEqual(self.player.health, left)

class TappedSwitch(GameTest):
    def tap(self):
        self.hold(pygame.K_q)
        self.frames(2)
        self.hold()

    def test_a_tap_during_a_swing_or_dodge_changes_the_weapon_after_it(self):
        self.open_ground()
        self.player.start_attack()
        self.frames(2)
        self.tap()
        self.assertEqual(self.player.weapon_name, 'sword')
        self.frames(FPS // 2)
        self.assertEqual(self.player.weapon_name, 'lance')
        self.player.dodge()
        self.tap()
        self.frames(FPS // 2)
        self.assertEqual(self.player.weapon_name, 'axe')

    def test_two_taps_go_two_further(self):
        self.open_ground()
        self.player.start_attack()
        for _ in range(2):
            self.tap()
            self.frames(2)
        self.frames(FPS // 2)
        self.assertEqual(self.player.weapon_name, 'axe')

class WaveAlongWalls(GameTest):
    def flown(self, facing, wall):
        """How far a wave gets with a row of walls at this side of the player."""
        self.open_ground()
        self.level.grass_sprites.empty()
        body = self.player.hitbox
        x, y = {'above': (body.x, body.top - TILESIZE + 5), 'left': (body.left - TILESIZE, body.y), 'ahead': (body.right + 40, body.top)}[wall]
        for i in range(-6, 7):
            shift = (i * TILESIZE, 0) if wall == 'above' else (0, i * TILESIZE)
            Tile((x + shift[0], y + shift[1]), [self.level.obstacle_sprites], 'invisible')
        self.player.facing = facing
        self.player.riposte_end = gameclock.now() + 100 # a finishing blow
        self.player.start_attack()
        wave = self.player.spell_sprites.sprites()[0]
        self.frames(FPS // 2)
        self.assertFalse(wave.alive())
        return wave.travelled

    def test_a_wall_above_the_player_does_not_stop_it(self):
        self.assertGreaterEqual(self.flown('right', 'above'), WAVE_RANGE)

    def test_a_wall_on_the_left_does_not_stop_it(self):
        self.assertGreaterEqual(self.flown('down', 'left'), WAVE_RANGE)

    def test_a_wall_ahead_does(self):
        self.assertLess(self.flown('right', 'ahead'), 60)

class WaveLands(GameTest):
    def test_a_wave_that_hits_is_the_finishing_blow_and_only_one_follows(self):
        self.open_ground()
        far = self.monster('raccoon', 200, speed = 0, attack_radius = 0, charges = False, knockback = 0)
        far.health, far.alert = 500, True
        self.player.facing = 'right'
        self.player.streak, self.player.streak_time = FINISHER_HITS - 1, gameclock.now() - 400
        self.swing()
        self.assertEqual(500 - far.health, WAVE_DAMAGE)
        self.assertEqual((self.player.finishers, self.player.streak), (1, 0))
        self.swing() # an ordinary one
        self.assertEqual(500 - far.health, WAVE_DAMAGE)
        self.assertEqual(self.player.finishers, 1)

    def test_blade_and_wave_count_once_together(self):
        self.open_ground()
        for dx in (80, 230):
            raccoon = self.monster('raccoon', dx, speed = 0, attack_radius = 0, charges = False, knockback = 0)
            raccoon.health, raccoon.alert = 500, True
        self.player.streak, self.player.streak_time = FINISHER_HITS - 1, gameclock.now() - 400
        self.swing()
        self.assertEqual((self.player.finishers, self.player.streak), (1, 0))

class WeaponsStay(GameTest):
    def in_hand(self):
        return self.player.weapon_name, self.player.last_weapon

    def test_the_weapon_used_before_is_still_there_in_the_next_round(self):
        self.open_ground()
        self.game.handle_key(pygame.K_3)
        self.frames()
        self.game.level = self.level.next_round('luck')
        self.assertEqual(self.in_hand(), ('axe', 'sword'))
        self.frames()
        self.game.handle_key(pygame.K_x)
        self.frames()
        self.assertEqual(self.in_hand(), ('sword', 'axe'))

    def test_one_chosen_during_the_last_swing_is_taken_up(self):
        self.player.start_attack()
        self.game.handle_key(pygame.K_2)
        self.game.level = self.level.next_round('luck')
        self.assertEqual(self.in_hand(), ('lance', 'sword'))

    def test_saves_without_it_or_with_nonsense_still_load(self):
        self.level.next_round('luck')
        for change in ({}, {'last_weapon': 'spoon'}, {'last_weapon': ['axe']}):
            progress = highscore._read()['progress']
            progress.pop('last_weapon', None)
            highscore.save_progress({**progress, **change})
            self.assertNotIn('last_weapon', highscore.load_progress())
            self.game.level = Level.resume(highscore.load_progress())
            self.assertEqual(self.in_hand(), ('sword', None))

class TurnedSwing(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()
        self.player.facing = 'right'

    def swing_then(self, wait, *keys):
        self.hold(pygame.K_SPACE)
        self.frames()
        self.hold()
        self.frames(wait)
        self.hold(*keys)
        self.frames()
        self.hold()
        return self.player.facing

    def test_a_direction_just_after_the_button_turns_the_swing(self):
        squid = self.monster('squid', 0, -70, speed = 0, attack_radius = 0)
        start = self.player.pos.copy()
        self.assertEqual(self.swing_then(2, pygame.K_UP), 'up')
        self.frames(5)
        self.assertLess(squid.health, squid.stats['health'])
        self.assertEqual(self.player.pos, start) # it turns, but does not walk
        weapons = [sprite for sprite in self.level.visible_sprites if hasattr(sprite, 'swing')]
        self.assertEqual(weapons, [self.player.weapon])

    def test_not_later(self):
        self.assertEqual(self.swing_then(8, pygame.K_UP), 'right')

    def test_not_once_it_has_hit(self):
        self.monster('squid', 60, speed = 0, attack_radius = 0)
        self.assertEqual(self.swing_then(2, pygame.K_UP), 'right')

    def test_a_wave_turns_too(self):
        self.player.riposte_end = gameclock.now() + 1000
        self.swing_then(1, pygame.K_UP)
        waves = self.player.spell_sprites.sprites()
        self.assertEqual([tuple(wave.direction) for wave in waves], [(0, -1)])

class FinishingBlows(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def target(self, dx = 80, name = 'raccoon'):
        raccoon = self.monster(name, dx, speed = 0, attack_radius = 0, charges = False, knockback = 0)
        raccoon.health, raccoon.alert = 1000, True
        return raccoon

    def strike(self, weapon, finisher):
        """One swing, and a moment for what follows."""
        self.player.end_attack()
        self.player.weapon_name = weapon
        self.player.streak = 0
        self.player.riposte_end = gameclock.now() + 100 if finisher else 0
        self.swing()
        self.frames(FPS // 4)

    def test_the_lance_reaches_further_ahead_only(self):
        self.level.draw = lambda: None
        near, far, behind = self.target(), self.target(230), self.target(-150, 'squid')
        damage = WEAPONS['lance']['damage']
        self.strike('lance', False)
        self.assertEqual([1000 - one.health for one in (near, far, behind)], [damage, 0, 0])
        self.strike('lance', True)
        more = round(damage * FINISHER_DAMAGE)
        self.assertEqual([1000 - one.health for one in (near, far, behind)], [damage + more, more, 0])

    def test_the_longer_lance_fits_every_direction(self):
        for facing, side in (('right', 'right'), ('left', 'left'), ('up', 'top'), ('down', 'bottom')):
            self.player.facing = facing
            edges = []
            for finisher in (False, True):
                self.player.weapon_name = 'lance'
                self.player.streak = 0
                self.player.riposte_end = gameclock.now() + 100 if finisher else 0
                self.player.start_attack()
                self.assertEqual(self.player.weapon.image.get_size(), self.player.weapon.rect.size)
                edges.append(getattr(self.player.weapon.swing.rect, side))
                self.player.end_attack()
            self.assertEqual(abs(edges[1] - edges[0]), WEAPONS['lance']['pierces'], facing)

    def test_the_rapier_hits_a_second_time(self):
        raccoon = self.target()
        damage = WEAPONS['rapier']['damage']
        self.strike('rapier', False)
        self.assertEqual(1000 - raccoon.health, damage)
        self.strike('rapier', True)
        self.assertEqual(1000 - raccoon.health, damage + round(damage * FINISHER_DAMAGE) + round(damage * FINISHER_DAMAGE / 2))
        self.assertEqual(self.level.second_hits, [])

    def test_the_sai_gives_more_energy(self):
        self.target()
        gains = []
        for finisher in (False, True):
            self.player.energy = 10
            self.strike('sai', finisher)
            gains.append(self.player.energy)
        self.assertAlmostEqual(gains[1] - gains[0], WEAPONS['sai']['more_energy'], delta = 0.2)

    def test_the_axe_never_makes_a_longer_stun_shorter(self):
        raccoon = self.target()
        raccoon.stunned_until = end = gameclock.now() + 5000
        self.strike('axe', True)
        self.assertEqual(raccoon.stunned_until, end)

    def test_the_words_about_weapons_fit_the_help_page(self):
        for trait in WEAPON_TRAITS.values():
            self.assertLess(500 + self.level.ui.small_font.size(trait)[0], WIDTH - 10, trait)

class DodgeHits(GameTest):
    def through(self, level):
        """Dodge through a monster, and return the damage it took."""
        self.open_ground()
        self.player.dodge_hit = level * UPGRADES['dodge_hit'][1]
        squid = self.monster('squid', 60, speed = 0, attack_radius = 0, knockback = 0)
        squid.alert = True
        self.player.facing = 'right'
        self.player.dodge()
        self.frames(FPS // 3)
        self.assertGreater(self.player.pos.x, squid.pos.x)
        return squid.stats['health'] - squid.health

    def test_only_with_the_upgrade(self):
        self.assertEqual(self.through(0), 0)

    def test_once_per_dodge_and_more_with_more(self):
        self.assertEqual(self.through(2), 20)

    def test_walking_through_does_nothing(self):
        self.open_ground()
        self.player.dodge_hit = 10
        squid = self.monster('squid', 0, speed = 0, attack_radius = 0)
        self.frames(10)
        self.assertEqual(squid.health, squid.stats['health'])

    def test_it_is_shown_as_a_number(self):
        self.assertEqual(self.level.describe_offer('dodge_hit'), 'Dodging hits for 10 (0 to 10)')
        self.assertEqual(self.level.describe_offer('pierce'), 'Fireballs go through one more (0 to 1)')

if __name__ == '__main__':
    unittest.main()
