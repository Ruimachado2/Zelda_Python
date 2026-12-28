from unittest import mock
from helpers import *
from hazards import Hazard
import options
from tile import Tile
from level import Level
from magic import MonsterFlame
from support import import_folder
from ui import draw_glow, draw_shade, night_sheet

class Grass(GameTest):
    def test_swings_cut_any_grass_in_the_way(self):
        self.open_ground()
        grass = next(iter(self.level.grass_sprites))
        body = self.player.hitbox.copy()
        for name in WEAPONS:
            self.player.weapon_name = name
            for off in range(-48, 49, 8):
                body.midtop = (grass.hitbox.centerx + off, grass.hitbox.bottom)
                self.put(self.player, *body.center)
                self.player.facing = 'up'
                self.player.start_attack()
                self.assertTrue(self.player.weapon.swing.rect.colliderect(grass.rect), (name, off))
                self.player.end_attack()

    def test_cut_grass_sometimes_restores_energy(self):
        self.open_ground()
        grass = self.level.grass_sprites.sprites()
        for piece, luck, gained in ((grass[0], 0, GRASS_ENERGY), (grass[1], 0.99, 0)):
            self.player.energy = 10
            with mock.patch('level.random', return_value = luck):
                self.level.cut_grass(piece)
            self.assertFalse(piece.alive())
            self.assertEqual(self.player.energy, 10 + gained)
        self.player.energy = self.player.max_energy - 1
        with mock.patch('level.random', return_value = 0):
            self.level.cut_grass(grass[2])
        self.assertEqual(self.player.energy, self.player.max_energy)

class LeavesInGrass(GameTest):
    def cut(self, health, chance):
        self.player.health = health
        grass = self.level.grass_sprites.sprites()[0]
        with mock.patch('level.random', return_value = chance):
            self.level.cut_grass(grass)
        return len(self.level.pickup_sprites)

    def test_they_are_found_only_when_hurt_and_lucky(self):
        self.assertEqual(self.cut(PLAYER_HEALTH, 0), 0)
        self.assertEqual(self.cut(50, GRASS_LEAF_CHANCE + 0.001), 0)
        self.assertEqual(self.cut(50, GRASS_LEAF_CHANCE - 0.001), 1)

class Night(GameTest):
    def brightness(self, dx):
        x, y = self.player.rect.center - self.level.visible_sprites.offset
        area = self.game.screen.subsurface((int(x) + dx - 30, int(y) - 30, 60, 60))
        return sum(pygame.transform.average_color(area)[:3])

    def test_only_some_rounds_are_dark_away_from_the_player(self):
        self.assertEqual([n for n in range(1, 13) if Level(n).night], [4, 8, 12])
        seen = {}
        for number in (3, 4):
            random.seed(2)
            self.game.level = Level(number)
            self.level.announce_frames = 0
            self.frames(2)
            seen[number] = self.brightness(0), self.brightness(-450)
        self.assertGreater(seen[4][0], seen[3][0] * 0.6)
        self.assertLess(seen[4][1], seen[3][1] * 0.4)

    def test_monsters_see_less_at_night(self):
        sight = {n: next(e for e in Level(n).enemy_sprites if e.name == 'squid').stats['notice_radius'] for n in (4, 5)}
        self.assertEqual(sight[4], sight[5] * NIGHT_SIGHT)

class Rain(GameTest):
    def test_fire_is_weaker_and_thunder_stronger(self):
        self.assertFalse(self.level.rain)
        thrown = {}
        for number in (4, 5):
            level = self.game.level = Level(number)
            self.open_ground()
            spirit = self.monster('spirit', 5000, speed = 0)
            self.player.cast_fireball()
            flame = MonsterFlame(spirit, (0, 0), [level.flame_sprites])
            self.assertLessEqual(spirit.stats['attack_radius'], flame.reach) # what it throws can arrive
            thrown[number] = next(iter(self.player.spell_sprites)).reach, flame.reach
            squid = self.monster('squid', THUNDER_RANGE * RAIN_THUNDER - 5, speed = 0)
            self.player.energy = PLAYER_ENERGY
            self.player.cast_thunder()
            level.thunder_hits()
            self.assertEqual(squid.health < squid.stats['health'], number == 5)
        self.assertEqual(thrown[5], tuple(reach * RAIN_FIRE for reach in thrown[4]))

    def test_it_falls_and_stands_still_while_paused(self):
        self.game.level = Level(5)
        self.frames(ANNOUNCE_FRAMES + 1)
        self.game.handle_key(pygame.K_p)
        looks = []
        for _ in range(2):
            self.frames(5)
            looks.append(pygame.image.tobytes(self.game.screen, 'RGB'))
        self.assertEqual(*looks)
        with mock.patch.object(self.level.ui, 'rain') as rain:
            self.frames()
            self.assertTrue(rain.called)
            self.game.level = Level(4)
            rain.reset_mock()
            self.frames()
            self.assertFalse(rain.called)

class Fog(GameTest):
    def test_monsters_notice_less_and_the_edges_fade(self):
        self.assertFalse(self.level.fog)
        level = self.game.level = Level(7)
        self.assertIn('There is fog - monsters only notice you from nearby', level.news())
        for enemy in level.enemy_sprites:
            self.assertEqual(enemy.stats['notice_radius'], MONSTERS[enemy.name]['notice_radius'] * FOG_SIGHT)
            if enemy.stats.get('throws'):
                self.assertLessEqual(enemy.stats['attack_radius'], enemy.stats['notice_radius'])
        middle = level.player.rect.center - level.visible_sprites.offset
        with mock.patch.object(level.ui, 'fog') as fog:
            level.draw()
            fog.assert_called_once()
            plain = self.game.screen.copy()
        level.draw()
        middle = [int(n) for n in level.player.rect.center - level.visible_sprites.offset]
        for new, old in zip(self.game.screen.get_at(middle), plain.get_at(middle)):
            self.assertAlmostEqual(new, old, delta = 3) # clear around the player
        edge = 5, HEIGTH // 2
        self.assertGreater(sum(self.game.screen.get_at(edge)[:3]), sum(plain.get_at(edge)[:3]))

class Camera(GameTest):
    def test_camera_stays_on_the_map(self):
        camera = self.level.visible_sprites
        width, height = camera.floor_rect.size
        self.level.obstacle_sprites.empty()
        for x, y in ((50, 50), (width - 50, height - 50), (width // 2, height // 2)):
            self.put(self.player, x, y)
            camera.custom_draw(self.player)
            view = pygame.Rect(camera.offset, (WIDTH, HEIGTH))
            self.assertTrue(camera.floor_rect.contains(view))
        self.assertEqual(view.center, (width // 2, height // 2))

class Map(GameTest):
    def test_dots_match_the_world(self):
        self.open_ground()
        self.player.rect.center = self.player.hitbox.center
        self.monster('squid', -600, speed = 0)
        self.frames()
        def colour(place):
            x, y = self.level.map.spot(place)
            return self.game.screen.get_at((round(x), round(y)))
        self.assertEqual(colour(self.player.hitbox.center), pygame.Color(MAP_COLOURS['player']))
        squid = next(e for e in self.level.enemy_sprites if e.pos.x < 20000)
        self.assertEqual(colour(squid.hitbox.center), pygame.Color(MAP_COLOURS['monster']))
        for corner in ((0, 0), self.level.visible_sprites.floor_rect.bottomright):
            x, y = self.level.map.spot(corner)
            self.assertTrue(self.game.screen.get_rect().collidepoint(x, y))

    def test_tab_makes_it_large_then_hides_it(self):
        from minimap import MiniMap
        self.addCleanup(setattr, MiniMap, 'shown', True)
        self.addCleanup(setattr, MiniMap, 'large', False)
        small = self.level.map.spot((0, 0))
        self.game.handle_key(pygame.K_TAB)
        self.frames()
        self.assertEqual(self.level.map.rect.center, (WIDTH // 2, HEIGTH // 2))
        self.assertTrue(self.game.screen.get_rect().contains(self.level.map.rect))
        self.assertNotEqual(self.level.map.spot((0, 0)), small)
        self.game.handle_key(pygame.K_TAB)
        with mock.patch.object(MiniMap, 'draw') as draw:
            self.frames()
            self.game.level = Level(2)
            self.frames()
            draw.assert_not_called()
            self.game.handle_key(pygame.K_TAB)
            self.frames()
            draw.assert_called_once()
        self.assertFalse(MiniMap.large)

class Loading(GameTest):
    def test_a_new_round_reads_no_images_again(self):
        Level(3) # a boss round uses every monster
        with mock.patch('pygame.image.load', side_effect = AssertionError('read again')):
            Level(3)

    def test_playing_leaves_shared_images_alone(self):
        def pictures():
            return [pygame.image.tobytes(image, 'RGBA') for folder in ('graphics/monsters/squid/attack', 'graphics/player/right')
                    for image in import_folder('./' + folder)]
        before = pictures()
        self.open_ground()
        squid = self.monster('squid', 55, speed = 0)
        self.player.facing = 'right'
        while self.player.health == PLAYER_HEALTH: # it glows, strikes and the player flickers
            self.frames()
        self.swing()
        self.player.dodge()
        self.frames(10)
        self.assertEqual(pictures(), before)

class Springs(GameTest):
    def test_it_heals_once_when_needed(self):
        self.open_ground()
        self.level.enemy_sprites.empty()
        self.monsters = self.level.add_enemy('squid', (30000, 30000)) # so the round goes on
        spring = self.level.spring
        self.put(self.player, *spring.rect.center)
        self.player.energy = 0
        self.player.health = round(PLAYER_HEALTH * SPRING_HEALTH) + 1
        self.frames(5)
        self.assertTrue(spring.full) # not wasted on a scratch
        self.player.health = 30
        self.frames()
        self.assertEqual(self.player.health, 30 + PLAYER_HEALTH * SPRING_HEALING)
        self.assertEqual(self.player.energy, PLAYER_ENERGY)
        self.player.health = 30
        self.frames(5)
        self.assertEqual(self.player.health, 30)
        self.assertFalse(spring.full)

    def test_it_can_be_reached_and_is_somewhere_else_next_round(self):
        places = set()
        for number in range(1, 6):
            level = Level(number)
            level.navigator.max_steps = 10 ** 6
            level.navigator.update(level.player.hitbox.center)
            place = level.spring.rect.center
            self.assertTrue({level.navigator.cell_of(place), *level.navigator.neighbours(level.navigator.cell_of(place))} & set(level.navigator.steps), number)
            self.assertGreater(pygame.math.Vector2(place).distance_to(level.player.hitbox.center), SPRING_DISTANCE - TILESIZE)
            places.add(place)
        self.assertEqual(len(places), 5)

class GrassFire(GameTest):
    def row(self, round_number = 1):
        """Pieces of grass next to each other, to the right of the player."""
        self.game.level = Level(round_number)
        self.open_ground()
        self.level.grass_sprites.empty()
        self.player.facing = 'right'
        x, y = self.player.hitbox.centerx + 100, self.player.hitbox.centery - 32
        return [Tile((x + i * TILESIZE, y), [self.level.visible_sprites, self.level.obstacle_sprites, self.level.grass_sprites], 'grass') for i in range(6)]

    def test_it_spreads_a_few_steps(self):
        grass = self.row()
        squid = self.monster('squid', 100 + 32 + 2 * TILESIZE, -60, speed = 0, attack_radius = 0)
        self.player.cast_fireball()
        self.frames(20)
        self.assertEqual([piece.alive() for piece in grass], [False] + [True] * 5)
        self.frames(FPS * GRASS_FIRE_GAP * GRASS_FIRE_STEPS // 1000 + 5)
        self.assertEqual([piece.alive() for piece in grass], [False] * (1 + GRASS_FIRE_STEPS) + [True] * (5 - GRASS_FIRE_STEPS))
        self.frames(FPS)
        self.assertLess(squid.health, squid.stats['health']) # stood in it
        self.assertEqual(self.level.grass_fires, {})

    def test_not_in_the_rain(self):
        grass = self.row(5)
        self.player.cast_fireball()
        self.frames(FPS)
        self.assertEqual(sum(piece.alive() for piece in grass), 5)

class Storm(GameTest):
    def test_lightning_warns_and_then_hurts_everyone_in_the_circle(self):
        self.game.level = Level(5)
        self.open_ground()
        self.frames(FPS * STORM_GAP[1] // 1000 + 1) # the clock may round down
        self.assertEqual(len(self.level.hazards), 1)
        strike = self.level.hazards[0]
        self.assertLessEqual(strike.pos.distance_to(self.player.pos), STORM_SPREAD)
        squid = self.monster('squid', 0, speed = 0, attack_radius = 0)
        self.put(squid, strike.pos.x + 40, strike.pos.y)
        self.put(self.player, *strike.pos)
        self.frames(FPS * STORM_WARNING // 1000 - 5)
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.frames(10)
        self.assertEqual(self.player.health, PLAYER_HEALTH - STORM_DAMAGE)
        self.assertEqual(squid.stats['health'] - squid.health, STORM_MONSTER_DAMAGE)
        self.assertEqual(self.player.hurt_by, 'lightning')
        self.assertFalse(self.level.hazards)

    def test_outside_the_circle_or_without_rain_nothing_happens(self):
        self.game.level = Level(4)
        self.open_ground()
        self.without_drawing()
        self.frames(FPS * 9)
        self.assertFalse(self.level.hazards)
        x, y = self.player.hitbox.center
        self.level.hazards.append(Hazard((x + STORM_RADIUS + 20, y), STORM_RADIUS, 100, 50, 50, 'a test', 'thunder'))
        self.frames(10)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

class MapView(GameTest):
    def test_the_map_outlines_what_is_on_screen(self):
        self.frames(2)
        area = self.level.map
        corner = area.spot(self.level.visible_sprites.offset)
        self.level.enemy_sprites.empty()
        area.draw(self.game.screen, self.level)
        self.assertEqual(self.game.screen.get_at((round(corner.x) + 5, int(corner.y))), pygame.Color(MAP_COLOURS['view']))
        self.assertTrue(area.rect.contains(pygame.Rect(corner, (WIDTH * MAP_SCALE, HEIGTH * MAP_SCALE))))

class Shadows(GameTest):
    def test_everyone_stands_on_a_shadow_of_their_size(self):
        level = Level(3)
        widths = {}
        for one in (level.player, *level.enemy_sprites):
            place = one.shadow_place()
            self.assertLess(abs(place.centerx - one.rect.centerx), 2)
            self.assertTrue(one.rect.top < place.centery < one.rect.bottom + 4, one)
            widths['boss' if getattr(one, 'boss', False) else getattr(one, 'name', 'player')] = place.width
        self.assertGreater(widths['boss'], widths['raccoon'])
        self.assertGreater(widths['raccoon'], widths['squid'])

class Evening(GameTest):
    def test_the_round_before_a_night_is_warmer(self):
        self.assertEqual([number for number in range(1, 13) if Level(number).evening], [3, 7, 11])
        def warmth():
            red, _, blue = pygame.transform.average_color(self.game.screen)[:3]
            return red - blue
        self.level.visible_sprites.custom_draw(self.player)
        before = warmth()
        self.level.ui.evening()
        self.assertGreater(warmth(), before + 10)

class SpecialOnMap(GameTest):
    def test_a_special_monster_has_its_own_colour(self):
        self.open_ground()
        enemy = self.monster('bamboo', 600, 300, speed = 0)
        spot = self.level.map.spot(enemy.pos)
        colour = lambda: self.game.screen.get_at((int(spot.x), int(spot.y))) # circles are drawn at whole pixels
        self.frames()
        self.assertEqual(colour(), pygame.Color(MAP_COLOURS['monster']))
        enemy.become_special()
        self.frames()
        self.assertEqual(colour(), pygame.Color(MAP_COLOURS['special']))

class Treasure(GameTest):
    def test_it_is_somewhere_else_each_round_and_never_in_the_pool(self):
        places = set()
        for number in range(1, 9):
            level = Level(number)
            self.assertNotEqual(level.chest.rect.center, level.spring.rect.center)
            self.assertFalse(level.obstacle_sprites.touching(level.chest.rect))
            self.assertGreaterEqual(level.player.pos.distance_to(level.chest.rect.center), SPRING_DISTANCE - TILESIZE)
            places.add(level.chest.rect.center)
        self.assertGreater(len(places), 4)

    def test_touching_it_gives_points_and_a_star_once(self):
        self.game.level = Level(2, 0, 'Hard')
        self.open_ground()
        self.level.enemy_sprites.sprites()[0].notice = lambda *a: False
        self.frames(2)
        self.assertFalse(self.level.chest.opened)
        self.put(self.player, *self.level.chest.rect.center)
        self.level.pickup_sprites.empty()
        self.frames(1)
        self.assertTrue(self.level.chest.opened)
        self.assertEqual(self.level.score, round(CHEST_SCORE * DIFFICULTIES['Hard'][1]))
        self.assertEqual(len(self.level.pickup_sprites), 1)
        self.frames(3)
        self.assertEqual(self.level.score, round(CHEST_SCORE * DIFFICULTIES['Hard'][1]))

class WayToSpring(GameTest):
    def test_an_arrow_shows_it_when_badly_hurt(self):
        def shown():
            self.frames()
            return self.level.points_to_spring()
        self.assertFalse(shown())
        self.player.health = PLAYER_HEALTH * LOW_HEALTH
        self.assertTrue(shown())
        self.level.spring.dry()
        self.assertFalse(shown())
        self.level.spring.fill()
        self.put(self.player, self.level.spring.rect.centerx + 150, self.level.spring.rect.centery)
        self.assertFalse(shown()) # it can be seen

class FireLight(GameTest):
    def test_a_burning_monster_can_be_seen_at_night(self):
        self.game.level = Level(4)
        self.level.announce_frames = self.level.fade_frames = 0
        self.open_ground()
        enemy = self.monster('squid', -480, speed = 0)
        def brightness():
            self.frames()
            x, y = enemy.rect.center - self.level.visible_sprites.offset
            return sum(pygame.transform.average_color(self.game.screen.subsurface((int(x) - 40, int(y) - 40, 80, 80)))[:3])
        dark = brightness()
        enemy.ignite()
        self.assertGreater(brightness(), dark * 2)

    def test_it_works_at_every_edge_of_the_screen(self):
        for light in ((0, 0), (WIDTH, HEIGTH), (WIDTH // 2, HEIGTH // 2)):
            self.level.ui.night(light, [(0, 0), (WIDTH, 0), (-FIRE_LIGHT, 5), (99999, 5)] * 5)

class FullCircle(GameTest):
    def test_the_ground_in_a_circle_changes_colour_as_it_fills(self):
        ui, screen = self.level.ui, self.game.screen
        looks = []
        for share in (0.1, 0.9):
            screen.fill('black')
            ui.danger((400, 300), 80, share)
            looks.append(screen.get_at((440, 300))[:3])
        self.assertEqual(looks[0], (0, 0, 0))
        self.assertGreater(looks[1][0], 50)

class Barrels(GameTest):
    def start(self, number = 2):
        """One barrel to the right of the player, on open ground."""
        self.game.level = Level(number)
        self.open_ground()
        barrel, *others = self.level.barrel_sprites
        for other in others:
            other.kill()
        barrel.rect.center = barrel.hitbox.center = self.player.hitbox.centerx + 70, self.player.hitbox.centery
        self.level.obstacle_sprites.add(barrel)
        return barrel

    def test_they_stand_in_the_open_and_close_no_way(self):
        self.assertFalse(self.level.barrel_sprites)
        for number in range(2, 20):
            level = Level(number)
            self.assertEqual(len(level.barrel_sprites), BARRELS)
            for barrel in level.barrel_sprites:
                self.assertEqual(level.obstacle_sprites.touching(barrel.rect.inflate(60, 60)), [barrel.hitbox])
                self.assertFalse(barrel.rect.colliderect(level.chest.rect) or barrel.rect.colliderect(level.spring.rect))
                self.assertFalse([enemy for enemy in level.enemy_sprites if enemy.hitbox.colliderect(barrel.hitbox)])
                self.assertGreaterEqual(level.player.pos.distance_to(barrel.rect.center), BARREL_DISTANCE)

    def test_a_struck_one_hurts_everyone_near_it_and_is_gone(self):
        barrel = self.start()
        squid = self.monster('squid', 150, speed = 0, attack_radius = 0)
        self.swing()
        self.assertEqual(self.player.health, PLAYER_HEALTH)
        self.assertEqual(len(self.level.hazards), 1)
        self.frames(FPS * BARREL_FUSE // 1000 + 2)
        self.assertEqual(self.player.health, PLAYER_HEALTH - BARREL_DAMAGE)
        self.assertEqual(self.player.hurt_by, 'an exploding barrel')
        self.assertEqual(squid.stats['health'] - squid.health, BARREL_MONSTER_DAMAGE * (1 + ROUND_GROWTH))
        self.assertFalse(barrel.alive())
        self.assertFalse(self.level.obstacle_sprites.touching(barrel.hitbox))

    def test_there_is_time_to_get_away(self):
        self.start()
        self.swing()
        self.hold(pygame.K_LEFT)
        self.frames(FPS * BARREL_FUSE // 1000)
        self.assertEqual((self.player.health, self.level.hazards), (PLAYER_HEALTH, []))

    def test_fire_charges_and_other_explosions_light_one(self):
        def fire(barrel):
            self.player.facing = 'right'
            self.player.cast_fireball()
        def charge(barrel):
            barrel.rect.y += 52 # beside its way, or it would not charge
            barrel.hitbox.y += 52
            raccoon = self.monster('raccoon', 300, speed = 0)
            raccoon.alert = True
            self.frames(FPS * (CHARGE_WINDUP + CHARGE_TIME) // 1000)
        def lightning(barrel):
            self.level.hazards.append(Hazard(barrel.rect.center, 50, 1, 0, 1, 'a test', 'thunder'))
        for light in (fire, charge, lightning):
            barrel = self.start()
            self.player.take_damage = lambda amount: False
            light(barrel)
            self.frames(12)
            self.assertIsNotNone(barrel.burst_time, light)

class Shrines(GameTest):
    def start(self):
        self.game.level = Level(2)
        self.open_ground()
        self.level.announce_frames = 0
        x, y = self.level.shrine.hitbox.center
        self.put(self.player, x - 75, y)
        return self.level.shrine

    def test_it_stands_in_the_open(self):
        self.assertIsNone(self.level.shrine)
        for number in range(2, 20):
            level = Level(number)
            place = level.shrine.rect
            self.assertEqual(level.obstacle_sprites.touching(place.inflate(60, 40)), [level.shrine.hitbox])
            self.assertGreaterEqual(level.player.pos.distance_to(place.center), SPRING_DISTANCE)
            self.assertFalse([other for other in (level.chest, level.spring, *level.barrel_sprites) if other.rect.colliderect(place)])
            self.assertFalse([enemy for enemy in level.enemy_sprites if enemy.hitbox.colliderect(level.shrine.hitbox)])

    def test_a_swing_trades_health_for_damage_once(self):
        shrine = self.start()
        self.frames()
        self.assertEqual(self.level.shrine_hint(), 'Strike the shrine: 25 health for 25% more damage')
        self.swing()
        self.assertEqual(self.player.health, PLAYER_HEALTH * (1 - SHRINE_COST))
        self.assertEqual((shrine.used, self.level.shrine_hint(), self.player.hits_taken), (True, None, 0))
        self.swing()
        self.assertEqual(self.player.health, PLAYER_HEALTH * (1 - SHRINE_COST))
        squid = self.monster('squid', 60, speed = 0, attack_radius = 0)
        squid.alert = True
        for own, damage in ((True, 20 * SHRINE_DAMAGE), (False, 20)):
            before = squid.health
            self.level.hit_enemy(squid, 20, object(), (0, 0), own = own)
            self.assertEqual(before - squid.health, damage)
        self.assertEqual(Level(3).blessing, 1) # until the end of the round

    def test_it_never_kills_and_does_nothing_in_a_fight(self):
        shrine = self.start()
        self.player.health = 25
        self.swing()
        self.assertFalse(shrine.used)
        self.assertEqual(self.level.shrine_hint(), 'You are too weak for the shrine')
        self.player.health = 100
        squid = self.monster('squid', 0, -300, speed = 0, attack_radius = 0)
        squid.alert = True
        self.swing()
        self.assertFalse(shrine.used)
        self.assertIn('after you', self.level.shrine_hint())
        for text in (self.level.shrine_hint(), 'Strike the shrine: 99 health for 25% more damage'):
            self.assertLess(WIDTH // 2 + self.level.ui.small_font.size(f' {text} ')[0] // 2, self.level.map.rect.left) # beside the map

class HiddenByTheDark(GameTest):
    def start(self, number, away):
        self.game.level = Level(number)
        self.open_ground()
        self.put(self.player, 1600, 1600) # away from the edges of the map
        enemy = self.monster('squid', away, speed = 0, notice_radius = 0, attack_radius = 0)
        self.level.spring.rect.center = enemy.hitbox.center
        self.player.health = 1
        self.frames()
        return enemy

    def test_an_arrow_points_to_what_the_dark_or_fog_hides(self):
        for number, light in ((1, WIDTH), (4, NIGHT_LIGHT), (7, FOG_LIGHT)):
            for away in (200, 500):
                enemy = self.start(number, away)
                self.assertEqual(self.level.hidden_target(), None if away < light else enemy, (number, away))
                self.assertEqual(self.level.points_to_spring(), away >= light, (number, away))

    def test_fire_shows_a_monster_at_night_but_not_in_fog(self):
        for number, hidden in ((4, False), (7, True)):
            enemy = self.start(number, 500)
            enemy.ignite()
            self.assertEqual(self.level.hidden_target() is enemy, hidden)

class StoppedCharges(GameTest):
    def test_a_charge_that_never_began_lights_no_barrel(self):
        for stopped in (True, False):
            self.game.level = Level(2)
            self.open_ground()
            self.player.take_damage = lambda amount: False
            raccoon = self.monster('raccoon', 300, speed = 0, cooldown = 10 ** 6)
            raccoon.alert = True
            barrel = self.level.barrel_sprites.sprites()[0]
            barrel.rect.center = barrel.hitbox.center = raccoon.hitbox.centerx, raccoon.hitbox.centery + 52
            self.frames(10)
            self.assertTrue(raccoon.preparing_charge)
            if stopped:
                raccoon.interrupt()
            self.frames(FPS * (CHARGE_WINDUP + CHARGE_TIME) // 1000)
            self.assertEqual(barrel.burst_time is None, stopped)

class RustlingGrass(GameTest):
    def test_it_can_be_reached_and_is_somewhere_else_each_round(self):
        before = None
        for number in range(1, 12):
            level = Level(number)
            places = [grass.hitbox.center for grass in level.rustling]
            self.assertEqual(len(places), RUSTLING)
            self.assertNotEqual(places, before)
            self.assertEqual(len(set(level.rustling.values())), RUSTLING)
            for place in places:
                self.assertLessEqual(sum(pygame.math.Vector2(place).distance_to(other) < RUSTLING_APART for other in places), 1)
            before = places
        self.assertLess(min(self.player.pos.distance_to(grass.hitbox.center) for grass in self.level.rustling), RUSTLING_APART)

    def test_it_moves_now_and_then_and_stays_where_it_is(self):
        grass = list(self.level.rustling)[0]
        places = []
        for _ in range(FPS * RUSTLE_EVERY // 1000):
            self.frames()
            places.append(grass.rect.centerx - grass.hitbox.centerx)
        self.assertGreater(len(set(places)), 4)
        self.assertGreater(places.count(0), len(places) / 2)
        self.assertLessEqual(max(map(abs, places)), RUSTLE_SWAY)

    def test_cutting_it_gives_what_it_hides_once_but_fire_destroys_it(self):
        for grass, kind in list(self.level.rustling.items())[:2]:
            blade = pygame.sprite.Sprite()
            blade.rect = grass.hitbox.inflate(-20, -20)
            self.player.health = self.player.max_health # so no other leaves are found
            self.level.cut_grass(blade)
            self.assertEqual([type(item) for item in self.level.pickup_sprites], [kind])
            self.level.pickup_sprites.empty()
        burning = list(self.level.rustling)[0]
        self.level.grass_fires[burning] = 0, 0
        self.level.burn_grass()
        self.assertEqual((self.level.rustling, len(self.level.pickup_sprites)), ({}, 0))

    def test_the_first_round_explains_it_until_one_was_cut(self):
        self.assertIsNone(self.level.rustle_hint())
        grass = list(self.level.rustling)[0]
        self.put(self.player, grass.hitbox.centerx - 100, grass.hitbox.centery)
        self.assertIn('cut it', self.level.rustle_hint())
        del self.level.rustling[grass]
        self.put(self.player, *list(self.level.rustling)[0].hitbox.center)
        self.assertIsNone(self.level.rustle_hint())


class CalmBarrels(GameTest):
    def test_a_lit_barrel_only_glows_when_flashing_is_off(self):
        self.addCleanup(options.load)
        self.addCleanup(highscore.save_options, [])
        for flashing in (True, False):
            self.game.level = Level(2)
            self.open_ground()
            barrel = self.level.barrel_sprites.sprites()[0]
            self.level.light_barrel(barrel)
            seen = set()
            for _ in range(FPS * BARREL_FUSE // 1000 - 2):
                self.frames()
                seen.add(barrel.pictures.index(barrel.image))
            self.assertEqual(seen, {0, 1} if flashing else {1})
            options.toggle('flashing')

class QuickNights(GameTest):
    def test_fires_light_the_night_as_before_without_a_new_picture_each_time(self):
        screen, ground = self.game.screen, self.level.visible_sprites.floor_surface
        shade = draw_shade((5, 8, 30), NIGHT_DARKNESS, NIGHT_LIGHT)
        sheet = night_sheet()
        for light in ((640, 360), (0, 0), (1280, 720), (333.5, 71)):
            light = pygame.math.Vector2(light)
            for fires in ([(300, 200)], [(640, 400), (700, 420), (-100, 700)], []):
                screen.blit(ground, (0, 0))
                dark = shade.subsurface((WIDTH - light.x, HEIGTH - light.y, WIDTH, HEIGTH)).copy()
                for x, y in fires:
                    dark.blit(draw_glow(NIGHT_DARKNESS, FIRE_LIGHT), (x - FIRE_LIGHT, y - FIRE_LIGHT), special_flags = pygame.BLEND_RGBA_SUB)
                screen.blit(dark, (0, 0))
                wanted = pygame.image.tobytes(screen, 'RGB')
                screen.blit(ground, (0, 0))
                self.level.ui.night(light, [pygame.math.Vector2(fire) for fire in fires])
                self.assertTrue(pygame.image.tobytes(screen, 'RGB') == wanted, (light, fires))
                if fires:
                    self.assertTrue(sheet.get_buffer().raw == dark.get_buffer().raw)
        self.assertIs(night_sheet(), sheet)

if __name__ == '__main__':
    unittest.main()
