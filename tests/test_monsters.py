from unittest import mock
from helpers import *
import sound
from magic import MonsterFlame
from tile import Tile
from hazards import Hazard
from level import Level

class MonsterBehaviour(GameTest):
    def test_stacked_monsters_spread_out(self):
        self.open_ground()
        self.player.take_damage = lambda amount: False
        pack = [self.monster('squid', 200 + i) for i in range(4)]
        self.frames(200)
        gaps = [pygame.math.Vector2(a.hitbox.center).distance_to(b.hitbox.center)
                for i, a in enumerate(pack) for b in pack[i + 1:]]
        self.assertGreater(min(gaps), 40)

    def test_monsters_find_a_way_round(self):
        self.player.take_damage = lambda amount: False
        enemy, *others = [e for e in self.level.enemy_sprites if e.name == 'squid']
        for other in self.level.enemy_sprites:
            if other is not enemy:
                other.kill()
        enemy.stats = dict(enemy.stats, notice_radius = 5000)
        self.frames()
        cells = sorted(c for c, steps in self.level.navigator.steps.items() if 4 <= steps <= 10)
        for x, y in random.sample(cells, 15):
            self.put(enemy, x * TILESIZE + 32, y * TILESIZE + 32)
            enemy.alert = True
            for _ in range(400):
                self.frames()
                if enemy.status != 'move':
                    break
            self.assertNotEqual(enemy.status, 'move', f'stuck starting from tile {x, y}')

    def test_walls_block_sight_until_hit(self):
        self.open_ground()
        x, y = self.player.hitbox.center
        for i in range(-2, 3):
            Tile((x + 80, y + i * TILESIZE - 32), [self.level.obstacle_sprites], 'invisible')
        enemy = self.monster('squid', 220)
        self.frames(30)
        self.assertEqual(enemy.status, 'idle')
        enemy.take_damage(1, 'test', (x, y))
        self.frames(30)
        self.assertEqual(enemy.status, 'move')

    def test_monsters_see_across_open_ground_and_give_up(self):
        self.open_ground()
        enemy = self.monster('squid', 300)
        self.frames(2)
        self.assertEqual(enemy.status, 'move')
        self.put(enemy, self.player.hitbox.centerx + 700, self.player.hitbox.centery)
        self.frames(2)
        self.assertEqual(enemy.status, 'idle')

class Volleys(GameTest):
    def test_spirits_take_turns(self):
        self.open_ground()
        self.player.take_damage = lambda amount: False
        spirits = [self.monster('spirit', dx, dy, speed = 0) for dx, dy in ((200, 0), (-200, 0), (0, 200))]
        throws = set()
        for _ in range(FPS * 6):
            self.frames()
            throws.update(enemy.last_attack for enemy in spirits if enemy.winding_up)
        times = sorted(throws)
        self.assertGreater(len(times), 4)
        self.assertGreaterEqual(min(b - a for a, b in zip(times, times[1:])), THROW_GAP)
        self.assertTrue(all(enemy.last_attack > 0 for enemy in spirits)) # nobody is left out

class Spirits(GameTest):
    def test_they_back_off_between_throws_but_can_be_caught(self):
        self.open_ground()
        spirit = self.monster('spirit', 100)
        self.frames(32)
        self.assertTrue(self.level.flame_sprites) # it throws first, standing still
        self.assertAlmostEqual(spirit.pos.x - self.player.pos.x, 100, delta = 5)
        self.frames(FPS // 2)
        self.assertGreater(spirit.pos.x - self.player.pos.x, 135)
        gap = spirit.pos.x - self.player.pos.x
        spirit.last_attack = gameclock.now()
        self.assertGreater(self.player.speed, spirit.stats['speed'])
        for _ in range(FPS):
            self.hold(pygame.K_RIGHT)
            self.frames()
        self.assertLess(spirit.pos.x - self.player.pos.x, gap)

    def test_others_do_not_back_off(self):
        self.open_ground()
        squid = self.monster('squid', 50)
        squid.last_attack = gameclock.now()
        self.frames(20)
        self.assertLessEqual(squid.pos.x - self.player.pos.x, 51)

class Bamboo(GameTest):
    def test_they_call_others_nearby_once(self):
        self.open_ground()
        seer = self.monster('bamboo', 280)
        near = self.monster('bamboo', 430)
        next_in_line = self.monster('bamboo', 440, 260)
        far = self.monster('bamboo', 500)
        squid = self.monster('squid', 480, 100)
        self.frames(2)
        self.assertTrue(seer.alert)
        self.assertTrue(near.alert)
        self.assertFalse(next_in_line.alert) # calls are not passed on
        self.assertFalse(squid.alert)
        self.assertFalse(far.alert) # too far from the player to join in
        self.assertEqual(len(self.level.number_sprites), 2) # a mark over each
        self.frames(60)
        self.assertFalse(next_in_line.alert)

    def test_a_lone_one_calls_nobody(self):
        self.open_ground()
        self.monster('bamboo', 280)
        self.frames(2)
        self.assertFalse(self.level.number_sprites)

class AngrySquid(GameTest):
    def walked(self, name, share):
        monster = self.monster(name, 300, attack_radius = 0)
        monster.health = monster.stats['health'] * share
        monster.alert = True
        before = monster.pos.x
        self.frames(20)
        monster.kill()
        return before - monster.pos.x

    def test_only_a_badly_hurt_squid_is_faster_but_not_than_the_player(self):
        self.open_ground()
        calm = self.walked('squid', 0.5)
        angry = self.walked('squid', 0.3)
        self.assertAlmostEqual(angry, calm * ANGRY_SPEED, delta = 3)
        self.assertLess(MONSTERS['squid']['speed'] * ANGRY_SPEED, PLAYER_SPEED)
        self.assertAlmostEqual(self.walked('bamboo', 0.3), self.walked('bamboo', 1), delta = 1)

class Charge(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()
        self.raccoon = self.monster('raccoon', 300)
        self.raccoon.alert = True

    def wait_for_charge(self):
        self.frames()
        self.assertTrue(self.raccoon.preparing_charge)
        start = self.raccoon.pos.copy()
        while not self.raccoon.charge_way:
            self.assertEqual(self.raccoon.pos, start) # stands still as a warning
            self.frames()

    def test_standing_still_gets_hit_once(self):
        self.wait_for_charge()
        while self.raccoon.charge_way:
            self.frames()
        self.assertEqual(self.player.health, PLAYER_HEALTH - MONSTERS['raccoon']['damage'])
        self.assertFalse(self.raccoon.preparing_charge) # has to rest before the next

    def test_stepping_aside_avoids_it(self):
        self.wait_for_charge()
        self.hold(pygame.K_UP)
        while self.raccoon.charge_way:
            self.frames()
        self.assertEqual(self.player.health, PLAYER_HEALTH)

    def test_no_charge_begins_during_another_warning(self):
        self.put(self.raccoon, self.player.pos.x + 80, self.player.pos.y)
        self.frames(2)
        self.assertTrue(self.raccoon.winding_up)
        self.put(self.raccoon, self.player.pos.x + 300, self.player.pos.y)
        self.frames(2)
        self.assertFalse(self.raccoon.preparing_charge) # its strike would land later without a warning
        self.assertTrue(self.raccoon.winding_up)

    def test_scenery_stops_and_stuns_it(self):
        self.wait_for_charge()
        x, y = self.player.hitbox.center
        Tile((x + 80, y - 32), [self.level.obstacle_sprites], 'invisible')
        while self.raccoon.charge_way:
            self.frames()
        stopped = self.raccoon.pos.copy()
        self.assertGreater(stopped.x, x + 80)
        self.frames(FPS)
        self.assertEqual((self.raccoon.pos, self.raccoon.status), (stopped, 'idle'))
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.frames(FPS)
        self.assertNotEqual(self.raccoon.pos, stopped)

class Stunned(GameTest):
    def test_hits_do_more_until_it_recovers(self):
        self.open_ground()
        raccoon = self.monster('raccoon', 300, speed = 0, attack_radius = 0, charges = False)
        raccoon.alert = True
        def hit():
            before = raccoon.health
            self.level.hit_enemy(raccoon, 20, object(), (0, 0))
            return before - raccoon.health
        raccoon.stunned_until = gameclock.now() + STUN_TIME
        with mock.patch.object(self.level.ui, 'stun_stars', wraps = self.level.ui.stun_stars) as stars:
            self.assertEqual(hit(), 20 * STUNNED_DAMAGE)
            self.frames()
            stars.assert_called_once()
            self.frames(FPS * 2)
            stars.reset_mock()
            self.assertEqual(hit(), 20)
            self.frames()
            stars.assert_not_called()

class WarningMark(GameTest):
    def test_it_shows_exactly_while_a_monster_prepares(self):
        self.open_ground()
        squid = self.monster('squid', 50, speed = 0)
        with mock.patch.object(self.level.ui, 'warning_mark', wraps = self.level.ui.warning_mark) as mark:
            seen = set()
            for _ in range(FPS):
                mark.reset_mock()
                preparing = squid.winding_up # it is drawn before the monster acts again
                self.frames()
                self.assertEqual(mark.called, preparing)
                seen.add(preparing)
            self.assertEqual(seen, {True, False})

class Boss(GameTest):
    def test_every_third_round_has_one_boss(self):
        for number, expected in ((1, 0), (2, 0), (3, 1), (4, 0), (6, 1)):
            level = Level(number)
            bosses = [e for e in level.enemy_sprites if e.boss]
            self.assertEqual(len(bosses), expected, number)
            self.assertEqual(level.boss, bosses[0] if bosses else None)

    def test_boss_is_bigger_and_tougher_but_can_be_killed(self):
        self.game.level = Level(BOSS_EVERY)
        boss = self.level.boss
        other = next(e for e in self.level.enemy_sprites if e.name == 'raccoon' and not e.boss)
        self.assertEqual(boss.stats['health'], other.stats['health'] * BOSSES['raccoon'][0])
        self.assertGreater(boss.image.get_width(), other.image.get_width())
        self.assertEqual(boss.hitbox.size, other.hitbox.size) # still fits everywhere
        boss.alert = True
        self.frames() # draws its bar
        self.player.health = 1
        self.level.hit_enemy(boss, 10 ** 6, object(), (0, 0))
        self.assertFalse(boss.alive())
        self.assertEqual(self.player.health, self.player.max_health)
        self.assertEqual(self.level.score, MONSTERS['raccoon']['score'] * BOSS_SCORE)
        self.frames(3)

class SpiritBoss(GameTest):
    def test_bosses_take_turns(self):
        self.assertEqual([Level(n).boss and Level(n).boss.name for n in (1, 3, 4, 6, 9, 12, 18, 36)],
                         [None, 'raccoon', None, 'spirit', 'bamboo', 'squid', 'spirit', 'squid'])

    def test_it_throws_three_flames_apart(self):
        self.game.level = Level(6)
        self.open_ground()
        boss = self.level.boss
        x, y = self.player.hitbox.center
        self.put(boss, x + 300, y)
        for _ in range(FPS):
            self.frames()
            if self.level.flame_sprites:
                break
        flames = self.level.flame_sprites.sprites()
        self.assertEqual(len(flames), 3)
        self.assertEqual(sorted(round(f.direction.angle_to((-1, 0))) % 360 for f in flames), [0, 22, 338])
        self.frames(FPS)
        self.assertEqual(self.player.health, PLAYER_HEALTH - boss.stats['damage']) # only the middle one can hit

class BambooBoss(GameTest):
    def setUp(self):
        super().setUp()
        self.game.level = Level(9)
        self.open_ground()
        self.player.take_damage = lambda amount: False
        self.boss = self.level.boss
        self.put(self.boss, self.player.pos.x + 300, self.player.pos.y)
        self.boss.stats['speed'] = 0
        self.boss.last_call = gameclock.now()

    def test_it_brings_helpers_up_to_a_limit(self):
        self.without_drawing()
        before = len(self.level.enemy_sprites)
        self.frames(FPS * HELPERS_COOLDOWN // 1000 - 5)
        self.assertEqual(len(self.level.enemy_sprites), before)
        self.frames(10)
        self.assertEqual(len(self.level.enemy_sprites), before + HELPERS)
        self.frames(FPS * HELPERS_COOLDOWN // 1000 * 3)
        self.assertEqual(len(self.level.enemy_sprites), before + HELPERS_LIMIT)
        helper = self.boss.helpers[0]
        self.player.luck = 100
        self.level.hit_enemy(helper, 10 ** 6, object(), (0, 0))
        self.assertFalse(helper.alive())
        self.assertEqual((self.level.score, self.level.kills, len(self.level.pickup_sprites)), (0, {}, 0))
        self.boss.kill()
        self.frames(FPS * HELPERS_COOLDOWN // 1000 + 5)
        self.assertEqual(len(self.level.enemy_sprites), before + HELPERS_LIMIT - 2)

    def test_it_starts_far_away(self):
        for number in (9, 18, 27, 36):
            level = Level(number)
            self.assertGreaterEqual(level.boss.pos.distance_to(level.player.pos), RACCOON_DISTANCE - TILESIZE)

    def test_helpers_never_appear_inside_scenery(self):
        self.without_drawing()
        x, y = self.boss.hitbox.center
        for dx, dy in ((TILESIZE, 0), (0, TILESIZE), (0, -TILESIZE)): # only the left side is free
            for shift in range(-3, 4):
                Tile((x - 32 + dx + (shift * TILESIZE if dy else 0), y - 32 + dy + (shift * TILESIZE if dx else 0)), [self.level.obstacle_sprites], 'invisible')
        self.boss.alert = True
        self.frames(FPS * HELPERS_COOLDOWN // 1000 + 1)
        for helper in self.boss.helpers:
            self.assertEqual(self.level.obstacle_sprites.touching(helper.hitbox), [])
            self.assertLess(helper.hitbox.centerx, x)

class BossFight(GameTest):
    def test_quick_hits_cannot_keep_a_boss_from_attacking(self):
        for number in (3, 6, 9):
            self.game.level = Level(number)
            self.without_drawing()
            self.open_ground()
            boss = self.level.boss
            boss.health = 10 ** 6
            self.put(boss, self.player.pos.x + 120, self.player.pos.y)
            self.player.take_damage = lambda amount: False
            attacks = set()
            for _ in range(FPS * 6):
                if _ % 21 == 0: # as fast as the rapier
                    boss.take_damage(1, object(), self.player.hitbox.center)
                self.frames()
                attacks.add(boss.last_attack)
            self.assertGreater(len(attacks), 2, boss.name)

class FuriousBoss(GameTest):
    def test_only_a_badly_hurt_boss_is_faster_but_not_than_the_player(self):
        for number in (3, 6, 9):
            level = self.game.level = Level(number)
            boss = level.boss
            self.assertEqual((boss.furious(), boss.pace()), (False, 1))
            boss.health = int(boss.stats['health'] * FURIOUS_HEALTH)
            self.assertEqual((boss.furious(), boss.pace()), (True, FURIOUS_PACE))
            self.assertLess(boss.stats['speed'] * boss.pace(), PLAYER_SPEED)
            level.ui.boss_bar(boss)
            other = next(enemy for enemy in level.enemy_sprites if not enemy.boss and enemy.name != 'squid')
            other.health = 1
            self.assertEqual((other.furious(), other.pace()), (False, 1))

    def test_it_charges_sooner(self):
        self.game.level = Level(3)
        self.open_ground()
        boss = self.level.boss
        x, y = self.player.hitbox.center
        self.put(boss, x + 300, y)
        boss.alert = True
        boss.charge_start = gameclock.now() - BOSS_CHARGE_COOLDOWN + 200
        self.assertFalse(boss.can_charge(self.player, self.level.navigator, 300))
        boss.health = 1
        self.assertTrue(boss.can_charge(self.player, self.level.navigator, 300))

class Golden(GameTest):
    def test_later_rounds_have_one_that_is_never_the_boss(self):
        self.assertFalse([e for e in self.level.enemy_sprites if e.golden])
        for number in (2, 3, 3, 3, 4, 6):
            golden = [e for e in Level(number).enemy_sprites if e.golden]
            self.assertEqual(len(golden), 1)
            self.assertFalse([e for e in golden if e.boss])

    def test_it_is_tougher_and_leaves_both_kinds_of_help(self):
        level = self.game.level = Level(2)
        golden = next(e for e in level.enemy_sprites if e.golden)
        twin = next((e for e in level.enemy_sprites if e.name == golden.name and e is not golden))
        self.assertEqual(golden.stats['health'], twin.stats['health'] * GOLDEN_HEALTH)
        self.assertNotEqual(pygame.image.tobytes(golden.image, 'RGBA'), pygame.image.tobytes(twin.image, 'RGBA'))
        level.hit_enemy(golden, 10 ** 6, object(), (0, 0))
        self.assertEqual(level.score, MONSTERS[golden.name]['score'] * GOLDEN_SCORE)
        self.assertEqual(sorted(item.kind for item in level.pickup_sprites), ['leaf', 'star'])

class Mix(GameTest):
    def test_late_rounds_keep_every_kind(self):
        def mix(number):
            return sorted(e.name for e in Level(number).enemy_sprites)
        self.assertNotEqual(mix(PROMOTED_ROUNDS), mix(PROMOTED_ROUNDS + 1))
        for number in (PROMOTED_ROUNDS + 1, PROMOTED_ROUNDS + 2, 30):
            self.assertEqual(set(mix(number)), set(MONSTERS))
            self.assertEqual(mix(number), mix(PROMOTED_ROUNDS + 1))

class Hunters(GameTest):
    def leave(self, count):
        me = pygame.math.Vector2(self.player.hitbox.center)
        enemies = sorted(self.level.enemy_sprites, key = lambda enemy: -me.distance_to(enemy.pos))
        for enemy in enemies[count:]:
            enemy.kill()
        return enemies[:count]

    def test_the_last_ones_come_from_anywhere(self):
        self.without_drawing()
        self.player.take_damage = lambda amount: False
        me = pygame.math.Vector2(self.player.hitbox.center)
        far = self.leave(HUNTERS)
        self.assertGreater(min(me.distance_to(enemy.pos) for enemy in far), 1000)
        self.frames(FPS * 20)
        for enemy in far:
            self.assertLess(me.distance_to(enemy.pos), 600, enemy.name)

    def test_one_more_and_nobody_comes(self):
        far = self.leave(HUNTERS + 1)
        self.frames(30)
        self.assertFalse(self.level.hunt)
        self.assertFalse(any(enemy.hunting or enemy.alert for enemy in far))
        far[0].kill()
        with mock.patch.object(self.level.ui, 'announce', wraps = self.level.ui.announce) as announce:
            self.frames(ANNOUNCE_FRAMES)
        self.assertIn(['The last monsters are coming for you'], [call.args[1] for call in announce.call_args_list])

class Wandering(GameTest):
    def test_unaware_ones_stroll_near_their_place(self):
        self.without_drawing()
        self.put(self.player, 20000, 20000) # nobody can see the player
        places = {enemy: enemy.pos.copy() for enemy in self.level.enemy_sprites}
        moved = set()
        for _ in range(FPS * 12):
            self.frames()
            for enemy, place in places.items():
                distance = enemy.pos.distance_to(place)
                self.assertLess(distance, WANDER_RANGE + 60) # others may push it a little
                if distance > 15:
                    moved.add(enemy)
        self.assertGreater(len(moved), len(places) / 2)
        for enemy in places:
            self.assertEqual(self.level.obstacle_sprites.touching(enemy.hitbox), [])

    def test_one_that_was_led_away_stays_there(self):
        self.open_ground()
        squid = self.monster('squid', 1000)
        squid.next_stroll = 0
        place = squid.pos.copy()
        self.frames(FPS)
        self.assertLess(squid.pos.distance_to(place), WANDER_RANGE + 5)
        self.assertLess(squid.home.distance_to(place), 5)

class GivingUp(GameTest):
    def test_a_question_mark_shows_once_when_it_loses_the_player(self):
        self.open_ground()
        squid = self.monster('squid', 200, speed = 0)
        self.frames(2)
        self.assertTrue(squid.alert)
        x, y = self.player.hitbox.center
        self.put(self.player, x - 2000, y)
        with mock.patch('level.FloatingNumber') as number:
            self.frames(5)
        self.assertEqual([call.args[0] for call in number.call_args_list], ['?'])
        self.assertFalse(squid.alert)

class WallSlam(GameTest):
    def knock(self, wall):
        self.open_ground()
        squid = self.monster('squid', 100, speed = 0, attack_radius = 0)
        squid.alert = True
        if wall:
            Tile((squid.hitbox.right + 10, squid.hitbox.top - 10), [self.level.obstacle_sprites], 'invisible')
        health = squid.health
        self.level.hit_enemy(squid, 10, object(), self.player.hitbox.center)
        self.frames(30)
        return squid, health - squid.health

    def test_scenery_hurts_and_open_ground_does_not(self):
        self.assertEqual(self.knock(False)[1], 10)
        self.game.level = Level()
        squid, damage = self.knock(True)
        self.assertEqual(damage, 10 + WALL_DAMAGE)
        self.level.hit_enemy(squid, 10, object(), self.player.hitbox.center)
        self.frames(20)
        self.assertEqual(squid.stats['health'] - squid.health, 20 + WALL_DAMAGE) # not again so soon

    def test_upgrades_do_not_count_for_it(self):
        self.player.strength = 3
        self.assertEqual(self.knock(True)[1], 30 + WALL_DAMAGE)

class Trampling(GameTest):
    def test_a_charge_hurts_others_in_its_way_once(self):
        self.open_ground()
        raccoon = self.monster('raccoon', 300)
        squid = self.monster('squid', 170, 0, speed = 0, attack_radius = 0)
        aside = self.monster('spirit', 170, 200, speed = 0, attack_radius = 0)
        health = squid.health
        self.player.take_damage = lambda amount: False
        for _ in range(FPS * 2):
            self.frames()
        self.assertGreater(raccoon.charge_start, 0)
        self.assertEqual(health - squid.health, raccoon.stats['damage'])
        self.assertEqual(aside.health, aside.stats['health'])
        self.assertEqual(raccoon.health, raccoon.stats['health'])

class IcySpirits(GameTest):
    def test_more_of_them_in_later_rounds(self):
        def count(number):
            return sum(enemy.variant == 'icy' for enemy in Level(number).enemy_sprites)
        self.assertEqual([count(3), count(4), count(7), count(30)], [0, 1, 2, VARIANTS_LIMIT])

    def test_their_flame_slows_the_player(self):
        self.game.level = Level(4)
        self.open_ground()
        spirit = next(enemy for enemy in self.level.enemy_sprites if enemy.variant == 'icy')
        self.assertEqual(spirit.title(), 'an icy spirit')
        def walked():
            before = self.player.pos.x
            self.hold(pygame.K_LEFT)
            self.frames(20)
            self.hold()
            return before - self.player.pos.x
        normal = walked()
        flame = MonsterFlame(spirit, (0, 0), [self.level.visible_sprites, self.level.flame_sprites])
        flame.pos.update(self.player.hitbox.center)
        flame.speed = 0
        self.frames(2)
        self.assertTrue(self.player.chilled())
        self.assertAlmostEqual(walked(), normal * CHILL_PACE, delta = 3)
        self.frames(FPS * CHILL_TIME // 1000)
        self.assertAlmostEqual(walked(), normal, delta = 3)

class HealingBamboo(GameTest):
    def test_it_heals_others_nearby_but_not_itself(self):
        self.game.level = Level(5)
        self.open_ground()
        self.level.rain = False
        healer = next(enemy for enemy in self.level.enemy_sprites if enemy.variant == 'healing')
        x, y = self.player.hitbox.center
        self.put(healer, x + 330, y)
        near = self.monster('squid', 330, 100)
        far = self.monster('raccoon', 330, 100 + HEALING_RANGE + 200)
        for enemy in (healer, near, far):
            enemy.stats.update(speed = 0, attack_radius = 0, charges = False)
            enemy.health = 10
        self.frames(FPS * 2)
        healer.alert = True
        self.frames(2)
        self.assertEqual(near.health, 10 + round(near.stats['health'] * HEALING_SHARE))
        self.assertEqual((healer.health, far.health), (10, 10))
        self.frames(FPS * HEALING_GAP // 1000 - 5)
        self.assertEqual(near.health, 10 + round(near.stats['health'] * HEALING_SHARE)) # not more often

class FierySquid(GameTest):
    def test_it_explodes_a_moment_after_its_death(self):
        self.game.level = Level(6)
        self.open_ground()
        fiery = next(enemy for enemy in self.level.enemy_sprites if enemy.variant == 'fiery')
        x, y = self.player.hitbox.center
        self.put(fiery, x + 60, y)
        other = self.monster('raccoon', 60, 60, speed = 0, attack_radius = 0, charges = False)
        self.level.hit_enemy(fiery, 10 ** 6, object(), (x, y))
        self.assertFalse(fiery.alive())
        self.frames(FPS * BLAST_DELAY // 1000 - 5)
        self.assertEqual((self.player.health, other.health), (PLAYER_HEALTH, other.stats['health']))
        self.frames(10)
        self.assertEqual(PLAYER_HEALTH - self.player.health, BLAST_DAMAGE)
        self.assertEqual(self.player.hurt_by, 'a fiery squid')
        self.assertEqual(other.stats['health'] - other.health, BLAST_MONSTER_DAMAGE)

    def test_an_ordinary_one_does_not(self):
        squid = next(enemy for enemy in self.level.enemy_sprites if enemy.name == 'squid')
        self.level.hit_enemy(squid, 10 ** 6, object(), (0, 0))
        self.assertFalse(self.level.hazards)

class Sparkle(GameTest):
    def test_only_a_golden_monster_sparkles(self):
        self.game.level = Level(2)
        with mock.patch('enemy.Effect') as effect:
            self.frames(FPS * GOLDEN_SPARKLE * 3 // 1000)
        golden = next(enemy for enemy in self.level.enemy_sprites if enemy.golden)
        self.assertEqual([call.args[0] for call in effect.call_args_list], ['sparkle'] * 3)
        for call in effect.call_args_list:
            self.assertLess(golden.pos.distance_to(call.args[1]), golden.stats['size'] + WANDER_RANGE)

class Distance(GameTest):
    def test_monsters_far_away_are_quieter(self):
        volumes = [sound.nearness(distance) for distance in (0, SOUND_NEAR, 500, 800, 5000)]
        self.assertEqual(volumes[:2], [1, 1])
        self.assertEqual(volumes, sorted(volumes, reverse = True))
        self.assertEqual(volumes[-1], SOUND_FAR)
        self.open_ground()
        squid = self.monster('squid', 600, speed = 0)
        self.frames()
        with mock.patch('sound.play_at') as play:
            self.level.hit_enemy(squid, 1, object(), (0, 0))
        self.assertAlmostEqual(play.call_args.args[1], 600, delta = 2)

    def test_no_free_channel_is_fine(self):
        silent = mock.Mock()
        silent.play.return_value = None
        sound.play_at(silent, 100)

class BackingOff(GameTest):
    def test_a_spirit_keeps_away_exactly_until_it_can_throw_again(self):
        self.open_ground()
        spirit = self.monster('spirit', 100, cooldown = 2400)
        wait = lambda ms: setattr(spirit, 'last_attack', gameclock.now() - ms)
        wait(2300)
        self.assertTrue(spirit.backing_off(100))
        wait(2500)
        self.assertFalse(spirit.backing_off(100))
        spirit.chill() # and recovers more slowly
        self.assertTrue(spirit.backing_off(100))
        spirit.chilled_until = 0
        spirit.boss, spirit.health = True, 1 # furious: faster
        wait(2100)
        self.assertFalse(spirit.backing_off(100))

class MoreFury(GameTest):
    def boss_of(self, number):
        self.game.level = Level(number)
        self.without_drawing()
        self.open_ground()
        self.player.take_damage = lambda amount: False
        boss = self.level.boss
        self.put(boss, self.player.pos.x + 250, self.player.pos.y)
        boss.stats['speed'] = 0
        boss.health = 1
        self.assertTrue(boss.furious())
        return boss

    def test_a_furious_spirit_throws_five_flames(self):
        self.boss_of(6)
        for _ in range(FPS):
            self.frames()
            if self.level.flame_sprites:
                break
        self.assertEqual(len(self.level.flame_sprites), 5)

    def test_a_furious_bamboo_monster_brings_three(self):
        boss = self.boss_of(9)
        boss.last_call = gameclock.now() - HELPERS_COOLDOWN
        boss.alert = True
        self.frames(2)
        self.assertEqual(len(boss.helpers), FURIOUS_HELPERS)
        boss.last_call = gameclock.now() - HELPERS_COOLDOWN
        self.frames(2)
        self.assertEqual(len(boss.helpers), HELPERS_LIMIT + 1)

    def test_a_furious_raccoon_charges_again_sooner(self):
        boss = self.boss_of(3)
        boss.alert = True
        boss.charge_start = gameclock.now() - FURIOUS_CHARGE_COOLDOWN
        self.assertTrue(boss.can_charge(self.player, self.level.navigator, 250))
        boss.health = boss.stats['health']
        self.assertFalse(boss.can_charge(self.player, self.level.navigator, 250))

class SquidBoss(GameTest):
    def setUp(self):
        super().setUp()
        self.game.level = Level(12)
        self.without_drawing()
        self.open_ground()
        self.boss = self.level.boss
        self.put(self.boss, self.player.pos.x + 400, self.player.pos.y)
        self.boss.stats['speed'] = 0
        self.boss.alert = True
        self.boss.last_ink = gameclock.now() - INK_GAP - 100

    def test_it_spits_ink_at_the_player_and_around(self):
        self.frames(2)
        spots = self.level.hazards
        self.assertEqual(len(spots), INK_SPOTS)
        self.assertEqual(spots[0].pos, self.player.pos)
        self.assertTrue(all(round(spot.pos.distance_to(self.player.pos)) == INK_SPREAD for spot in spots[1:]))
        self.frames(FPS * INK_WARNING // 1000 + 2)
        self.assertEqual(self.player.health, PLAYER_HEALTH - min(PLAYER_HEALTH * MOST_DAMAGE, round(self.boss.stats['damage'] * INK_DAMAGE)))
        self.assertEqual(self.player.hurt_by, 'a giant squid')

    def test_ink_does_not_hurt_monsters_and_stepping_aside_helps(self):
        other = self.monster('squid', 0, 10, speed = 0, attack_radius = 0)
        self.frames(2)
        self.put(self.player, self.player.pos.x - 2000, self.player.pos.y)
        self.frames(FPS * INK_WARNING // 1000 + 2)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.assertEqual(other.health, other.stats['health'])

    def test_more_when_furious_and_none_from_far_away(self):
        self.boss.health = 1
        self.frames(2)
        self.assertEqual(len(self.level.hazards), INK_SPOTS + 2)
        self.level.hazards.clear()
        self.put(self.boss, self.player.pos.x + INK_RANGE + 50, self.player.pos.y)
        self.boss.last_ink = gameclock.now() - INK_GAP * 2
        self.frames(2)
        self.assertEqual(len(self.level.hazards), 0)

class StonyRaccoon(GameTest):
    def test_it_takes_half_unless_stunned(self):
        self.assertFalse([e for e in Level(6).enemy_sprites if e.variant == 'stony'])
        self.game.level = Level(7)
        stony = next(e for e in self.level.enemy_sprites if e.variant == 'stony')
        self.assertEqual((stony.name, stony.title()), ('raccoon', 'a stony raccoon'))
        stony.alert = True
        def loss():
            before = stony.health
            self.level.hit_enemy(stony, 40, object(), (0, 0))
            return before - stony.health
        self.assertEqual(loss(), round(40 * STONY_SHARE))
        stony.stun(1000)
        self.assertEqual(loss(), round(40 * STUNNED_DAMAGE))

class Sleepers(GameTest):
    def sleepers(self, number):
        return [e for e in Level(number).enemy_sprites if e.asleep]

    def test_some_ordinary_monsters_sleep_at_night(self):
        self.assertFalse(self.sleepers(3))
        asleep = self.sleepers(12)
        self.assertGreater(len(asleep), 5)
        self.assertFalse([e for e in asleep if e.boss or e.golden or e.variant])

    def test_it_wakes_up_when_the_player_is_near_or_hits_it(self):
        self.open_ground()
        enemy = self.monster('squid', 200)
        enemy.asleep = True
        self.frames(FPS)
        self.assertTrue(enemy.asleep) # an awake one would have come
        self.assertEqual(enemy.pos.x, self.player.pos.x + 200)
        before = enemy.health
        self.level.hit_enemy(enemy, 10, object(), (0, 0))
        self.assertEqual(before - enemy.health, 10 * SNEAK_DAMAGE)
        self.frames(2)
        self.assertFalse(enemy.asleep)
        other = self.monster('bamboo', SLEEP_HEARING - 10)
        other.asleep = True
        self.frames(2)
        self.assertFalse(other.asleep)

    def test_a_spirit_does_not_throw_in_its_sleep(self):
        self.open_ground()
        spirit = self.monster('spirit', 200)
        spirit.asleep = True
        self.frames(FPS * 2)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

class MoreGolden(GameTest):
    def test_later_rounds_have_more(self):
        for number, count in ((1, 0), (2, 1), (6, 1), (7, 2), (12, 2), (13, 3), (30, 3)):
            golden = [e for e in Level(number).enemy_sprites if e.golden]
            self.assertEqual(len(golden), count, number)
            self.assertFalse([e for e in golden if e.boss or e.variant])

class Thorns(GameTest):
    def test_who_hurts_the_player_is_hurt_too(self):
        for thorns in (0, 15):
            self.open_ground()
            self.player.thorns, self.player.health, self.player.hurt_time = thorns, PLAYER_HEALTH, None
            squid = self.monster('squid', 60, speed = 0)
            while self.player.health == PLAYER_HEALTH:
                self.frames()
            self.assertEqual(squid.stats['health'] - squid.health, thorns)
            squid.kill()

    def test_a_dodged_attack_does_not_count(self):
        self.player.thorns = 15
        self.player.dodge()
        self.assertFalse(self.level.enemy_sprites.sprites()[0].hurt(self.player))
        self.assertEqual(self.player.attackers, [])

class HitFromAfar(GameTest):
    def test_it_comes_for_the_player_and_is_only_surprised_once(self):
        self.open_ground()
        squid = self.monster('squid', 440, notice_radius = MONSTERS['squid']['notice_radius'] * FOG_SIGHT)
        def loss():
            before = squid.health
            self.level.hit_enemy(squid, 10, object(), self.player.hitbox.center)
            return before - squid.health
        self.assertEqual(loss(), 10 * SNEAK_DAMAGE)
        self.frames(20)
        self.assertTrue(squid.alert)
        self.assertEqual(loss(), 10)
        self.frames(FPS)
        self.assertLess(squid.pos.x - self.player.pos.x, 400)

    def test_it_gives_up_in_the_end(self):
        self.open_ground()
        squid = self.monster('squid', 1000, speed = 0)
        self.level.hit_enemy(squid, 10, object(), self.player.hitbox.center)
        self.frames(FPS * HURT_MEMORY // 1000 - 5)
        self.assertTrue(squid.alert)
        self.frames(10)
        self.assertFalse(squid.alert)

class ChargeAtAnAngle(GameTest):
    def charge_along(self, angle):
        """Run at a wall on the right; 0 degrees is straight at it."""
        self.game.level = Level()
        self.player.take_damage = lambda amount: False
        self.open_ground()
        raccoon = self.monster('raccoon', 0, -300)
        x, y = raccoon.hitbox.center
        for i in range(-3, 12):
            Tile((x + 60, y + i * TILESIZE), [self.level.obstacle_sprites], 'invisible')
        raccoon.charge_start = gameclock.now() - CHARGE_WINDUP
        raccoon.charge_way = pygame.math.Vector2(1, 0).rotate(angle)
        self.frames(FPS // 2)
        return raccoon.stunned()

    def test_scenery_stops_it_unless_it_only_grazes_it(self):
        self.assertEqual([self.charge_along(angle) for angle in (0, 25, 45, 75)], [True, True, True, False])

class FrozenCharge(GameTest):
    def charged(self, *chilled):
        """How far a charge gets, and whether it ended in a stun."""
        self.game.level = Level()
        self.player.take_damage = lambda amount: False
        self.open_ground()
        raccoon = self.monster('raccoon', -300, -300)
        if chilled:
            raccoon.chill()
        raccoon.charge_start = gameclock.now() - CHARGE_WINDUP
        raccoon.charge_way = pygame.math.Vector2(0, -1)
        before = raccoon.pos.y
        while raccoon.charge_way:
            self.frames()
        return before - raccoon.pos.y, raccoon.stunned()

    def test_frost_slows_it_without_stunning_it(self):
        normal, stunned = self.charged()
        self.assertFalse(stunned)
        slow, stunned = self.charged('chilled')
        self.assertFalse(stunned)
        self.assertAlmostEqual(slow, normal * FROST_PACE, delta = 5)

class HuntingHelpers(GameTest):
    def setUp(self):
        super().setUp()
        self.game.level = Level(9)
        self.without_drawing()
        self.open_ground()
        self.player.take_damage = lambda amount: False
        self.boss = self.level.boss
        self.put(self.boss, self.player.pos.x + 400, self.player.pos.y)
        self.boss.alert = True
        self.boss.stats['speed'] = 0

    def test_they_do_not_keep_the_last_ones_from_coming(self):
        self.boss.last_call = gameclock.now() - HELPERS_COOLDOWN
        self.frames(2)
        self.assertEqual(len(self.boss.helpers), HELPERS)
        others = [enemy for enemy in self.level.enemy_sprites if enemy is not self.boss and enemy not in self.boss.helpers]
        for enemy in others[HUNTERS - 1:]:
            enemy.kill()
        self.frames(2)
        self.assertTrue(self.level.hunt)
        self.assertTrue(all(enemy.hunting for enemy in self.level.enemy_sprites))

    def test_those_brought_later_do_not_lose_the_player(self):
        for enemy in self.level.enemy_sprites:
            if enemy is not self.boss:
                enemy.kill()
        self.boss.last_call = gameclock.now()
        self.frames(2)
        self.assertTrue(self.level.hunt)
        self.boss.last_call = gameclock.now() - HELPERS_COOLDOWN
        self.frames(2)
        helper = self.boss.helpers[0]
        self.put(helper, self.player.pos.x + 900, self.player.pos.y)
        self.frames(FPS)
        self.assertTrue(helper.alert)
        self.assertLess(helper.pos.x - self.player.pos.x, 800)

class AfterTheBoss(GameTest):
    def boss_of(self, number):
        self.game.level = Level(number)
        self.without_drawing()
        self.open_ground()
        boss = self.level.boss
        self.put(boss, self.player.pos.x + 380, self.player.pos.y)
        boss.stats['speed'] = 0
        boss.alert = True
        boss.last_ink = gameclock.now() - INK_GAP
        return boss

    def test_ink_vanishes_with_the_squid_but_lightning_stays(self):
        boss = self.boss_of(12)
        self.frames(2)
        self.assertEqual(len(self.level.hazards), INK_SPOTS)
        lightning = Hazard((0, 0), STORM_RADIUS, STORM_WARNING, STORM_DAMAGE, STORM_MONSTER_DAMAGE, 'lightning', 'thunder')
        self.level.hazards.append(lightning)
        self.level.hit_enemy(boss, 10 ** 6, object(), (0, 0))
        self.assertEqual(self.level.hazards, [lightning])
        self.frames(FPS * INK_WARNING // 1000 + 5)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

    def test_flames_vanish_with_the_spirit_but_not_those_of_others(self):
        boss = self.boss_of(6)
        other = next(enemy for enemy in self.level.enemy_sprites if enemy.name == 'spirit' and not enemy.boss)
        for enemy in (boss, other):
            MonsterFlame(enemy, (0, 0), [self.level.visible_sprites, self.level.flame_sprites])
        self.level.hit_enemy(boss, 10 ** 6, object(), (0, 0))
        self.assertEqual([flame.thrower for flame in self.level.flame_sprites], [other.title()])

    def test_lightning_that_kills_the_squid_as_its_ink_lands(self):
        boss = self.boss_of(12)
        boss.last_ink = gameclock.now()
        boss.health = 1
        for cause, damage in (('lightning', 40), (boss.title(), 0)):
            self.level.hazards.append(Hazard(boss.pos, STORM_RADIUS, 1, STORM_DAMAGE, damage, cause, 'thunder'))
        self.frames(2)
        self.assertFalse(boss.alive())
        self.assertFalse(self.level.hazards)

class OutOfBreath(GameTest):
    def boss_of(self, number, dx):
        self.game.level = Level(number)
        self.without_drawing()
        self.open_ground()
        self.player.take_damage = lambda amount: False
        boss = self.level.boss
        self.put(boss, self.player.pos.x + dx, self.player.pos.y)
        boss.alert = True
        boss.last_call = boss.last_ink = gameclock.now() # not at once
        return boss

    def rests(self, boss):
        """Wait until it is out of breath, and check that it then does nothing for the right time."""
        for _ in range(FPS * 3):
            self.frames()
            if boss.resting():
                break
        self.assertTrue(boss.resting())
        place = boss.pos.copy()
        self.frames(int(FPS * BOSS_REST / boss.pace() / 1000) - 3)
        self.assertEqual((boss.pos, boss.winding_up, boss.preparing_charge), (place, False, False))
        self.frames(6)
        self.assertFalse(boss.resting())

    def test_after_a_charge(self):
        self.rests(self.boss_of(3, 350))

    def test_after_throwing_flames(self):
        self.rests(self.boss_of(6, 100))

    def test_after_calling_helpers_and_less_when_furious(self):
        boss = self.boss_of(9, 400)
        boss.health = 1
        boss.last_call = gameclock.now() - HELPERS_COOLDOWN
        self.rests(boss)
        self.assertTrue(boss.helpers)

    def test_after_spitting_ink(self):
        boss = self.boss_of(12, 400)
        boss.last_ink = gameclock.now() - INK_GAP
        self.rests(boss)

    def test_ordinary_monsters_do_not_rest(self):
        raccoon = next(enemy for enemy in self.level.enemy_sprites if enemy.name == 'raccoon')
        raccoon.tire()
        self.assertFalse(raccoon.resting())

class RingOfFlames(GameTest):
    def setUp(self):
        super().setUp()
        self.game.level = Level(6)
        self.without_drawing()
        self.open_ground()
        self.boss = self.level.boss
        self.boss.stats.update(speed = 0, cooldown = 1500)
        self.put(self.boss, self.player.pos.x + 200, self.player.pos.y)

    def next_throw(self):
        """The flames of the next throw, and whether the boss showed just before that it would be a ring."""
        for _ in range(FPS * 4):
            self.frames()
            if self.level.flame_sprites:
                return self.level.flame_sprites.sprites(), ring
            ring = self.boss.ring_next() if self.boss.winding_up else None
        self.fail('it never threw')

    def test_every_third_throw_is_a_ring_that_spares_who_stands_still(self):
        counts = []
        for throw in range(1, 7):
            flames, warned = self.next_throw()
            counts.append(len(flames))
            self.assertEqual(warned, throw % RING_EVERY == 0)
            health = self.player.health
            self.frames(FPS)
            if throw % RING_EVERY == 0:
                self.assertEqual(self.player.health, health)
            self.player.health = self.player.max_health
            for flame in self.level.flame_sprites:
                flame.kill()
        self.assertEqual(counts, [len(BOSS_FLAMES)] * 2 + [RING_FLAMES] + [len(BOSS_FLAMES)] * 2 + [RING_FLAMES])

    def test_the_gap_is_wide_enough_close_up(self):
        for dx, dy in ((75, 0), (0, 75), (-55, 55)):
            self.boss.volleys = RING_EVERY - 1
            self.boss.last_attack = -self.boss.stats['cooldown']
            self.put(self.boss, self.player.pos.x + dx, self.player.pos.y + dy)
            flames, ring = self.next_throw()
            self.assertTrue(ring)
            self.frames(FPS // 2)
            self.assertEqual(self.player.health, PLAYER_HEALTH)
            for flame in self.level.flame_sprites:
                flame.kill()

    def test_it_glows_in_another_colour(self):
        def average(volleys):
            self.boss.volleys = volleys
            self.boss.winding_up, self.boss.last_attack, self.boss.frame_index = True, gameclock.now(), 0
            self.boss.update()
            return pygame.transform.average_color(self.boss.image)
        self.assertGreater(average(RING_EVERY - 1)[1], average(0)[1] + 10)

    def test_ordinary_spirits_never_do(self):
        spirit = next(enemy for enemy in self.level.enemy_sprites if enemy.name == 'spirit' and not enemy.boss)
        spirit.volleys = RING_EVERY - 1
        self.assertFalse(spirit.ring_next())
        self.assertEqual(len(spirit.volley()), 1)

class Sidestepping(GameTest):
    def waiting_spirit(self, dx):
        self.open_ground()
        self.player.take_damage = lambda amount: False
        spirit = self.monster('spirit', dx, cooldown = 10 ** 6)
        spirit.alert = True
        spirit.last_attack = gameclock.now() - 1000 # the pose is over
        return spirit

    def test_it_walks_around_the_player_while_waiting(self):
        spirit = self.waiting_spirit(200)
        self.frames(FPS)
        self.assertGreater(abs(spirit.pos.y - self.player.pos.y), 80)
        self.assertAlmostEqual(spirit.pos.distance_to(self.player.pos), 200, delta = 25)

    def test_it_stands_still_as_a_warning(self):
        spirit = self.waiting_spirit(200)
        self.frames(10)
        spirit.stats['cooldown'] = 0
        self.frames(2)
        self.assertTrue(spirit.winding_up)
        place = spirit.pos.copy()
        while spirit.winding_up:
            self.frames()
            self.assertEqual(spirit.pos, place)

    def test_it_turns_round_at_a_wall(self):
        spirit = self.waiting_spirit(200)
        x, y = spirit.hitbox.center
        for i in range(-4, 5):
            Tile((x - 32 + i * TILESIZE, y - 32 - spirit.side * 110), [self.level.obstacle_sprites], 'invisible')
        side = spirit.side
        self.frames(FPS)
        self.assertEqual(spirit.side, -side)
        self.assertGreater((spirit.pos.y - y) * side, 20)

    def test_it_slips_out_of_a_corner(self):
        spirit = self.waiting_spirit(100)
        x, y = spirit.hitbox.center
        for i in range(-2, 3):
            Tile((x + 34, y - 32 + i * TILESIZE), [self.level.obstacle_sprites], 'invisible')
        self.frames(FPS)
        self.assertGreater(spirit.pos.distance_to(self.player.pos), 135)

class HealersStayBehind(GameTest):
    def setUp(self):
        super().setUp()
        self.game.level = Level(5)
        self.open_ground()
        self.level.rain = False
        self.player.take_damage = lambda amount: False
        self.healer = next(enemy for enemy in self.level.enemy_sprites if enemy.variant == 'healing')
        self.put(self.healer, self.player.pos.x + 90, self.player.pos.y)
        self.healer.alert = True

    def test_it_backs_away_while_another_fights(self):
        squid = self.monster('squid', 60)
        squid.alert = True
        for _ in range(FPS * 2):
            self.frames()
            self.assertFalse(self.healer.winding_up)
        distance = self.healer.pos.distance_to(self.player.pos)
        self.assertGreater(distance, HEALER_DISTANCE - 5)
        self.assertLess(distance, HEALING_RANGE) # still near enough to heal
        self.assertLess(self.healer.stats['speed'], self.player.speed) # can be caught
        squid.kill()
        self.frames(FPS * 2)
        self.assertGreater(self.healer.last_attack, 0) # alone it attacks

    def test_two_healers_do_not_hide_behind_each_other(self):
        other = self.monster('bamboo', 120, 40)
        other.variant, other.alert = 'healing', True
        self.frames(2)
        self.assertFalse(self.healer.guarded or other.guarded)

class FetchingHelp(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()
        self.player.take_damage = lambda amount: False
        self.hurt = self.monster('bamboo', 60)
        self.hurt.alert = True
        self.hurt.health = int(self.hurt.stats['health'] * FLEE_HEALTH)

    def friend(self, dx):
        friend = self.monster('bamboo', dx)
        friend.next_stroll = 10 ** 9 # stays where it is
        return friend

    def test_it_runs_to_another_and_fetches_it_once(self):
        friend = self.friend(400)
        self.frames(FPS // 2)
        self.assertIs(self.hurt.fleeing_to, friend)
        self.assertFalse(friend.alert)
        self.assertGreater(self.hurt.pos.x - self.player.pos.x, 100)
        self.assertLess(self.hurt.stats['speed'] * FLEE_PACE, PLAYER_SPEED)
        self.frames(FPS + 30)
        self.assertTrue(friend.alert)
        self.assertIsNone(self.hurt.fleeing_to)
        friend.kill()
        self.friend(500)
        self.frames(10)
        self.assertIsNone(self.hurt.fleeing_to)

    def test_it_stays_when_it_is_not_alone_or_the_way_is_blocked(self):
        friend = self.friend(400)
        squid = self.monster('squid', 0, 100, speed = 0)
        squid.alert = True
        self.frames(5)
        self.assertIsNone(self.hurt.fleeing_to)
        squid.kill()
        x, y = self.player.hitbox.center
        Tile((x + 200, y - 32), [self.level.obstacle_sprites], 'invisible')
        self.frames(5)
        self.assertIsNone(self.hurt.fleeing_to)
        self.put(friend, x - 300, y) # behind the player
        self.frames(5)
        self.assertIsNone(self.hurt.fleeing_to)

    def test_it_does_not_run_after_one_that_died(self):
        friend = self.friend(400)
        self.frames(10)
        friend.kill()
        self.frames(2)
        self.assertIsNone(self.hurt.fleeing_to)
        self.assertFalse(self.hurt.calling)

class LosingHeart(GameTest):
    def fell(self, name, **stats):
        """A squid and a spirit are fighting beside this monster when it falls."""
        self.open_ground()
        big = self.monster(name, 150, 0, speed = 0, **stats)
        others = [self.monster('squid', 60, 0), self.monster('spirit', 100, 100)]
        for enemy in (big, *others):
            enemy.alert = True
        self.player.take_damage = lambda amount: False
        self.frames(5)
        self.assertTrue(others[0].winding_up)
        self.level.hit_enemy(big, 10 ** 6, object(), self.player.pos)
        return others

    def test_small_ones_run_when_a_raccoon_falls_and_then_come_back(self):
        others = self.fell('raccoon', charges = False)
        self.assertFalse(any(enemy.scared() for enemy in others)) # it only counts as big because it charges
        self.setUp()
        others = self.fell('raccoon', attack_radius = 0)
        before = [self.player.pos.distance_to(enemy.pos) for enemy in others]
        self.assertFalse(any(enemy.winding_up for enemy in others))
        self.frames(FPS)
        for enemy, distance in zip(others, before):
            self.assertGreater(self.player.pos.distance_to(enemy.pos), distance + 100)
        away = self.player.pos.distance_to(others[0].pos)
        self.frames(FPS * 2)
        self.assertLess(self.player.pos.distance_to(others[0].pos), away)

    def test_a_small_one_scares_nobody(self):
        self.assertFalse(any(enemy.scared() for enemy in self.fell('bamboo')))

    def test_only_those_near_it_that_fight(self):
        self.open_ground()
        raccoon = self.monster('raccoon', 200)
        far, unaware, other = self.monster('squid', 210 + SCARE_RANGE), self.monster('squid', 250), self.monster('raccoon', 300)
        far.alert = other.alert = True
        self.level.hit_enemy(raccoon, 10 ** 6, object(), self.player.pos)
        self.assertFalse(any(enemy.scared() for enemy in (far, unaware, other)))

if __name__ == '__main__':
    unittest.main()
