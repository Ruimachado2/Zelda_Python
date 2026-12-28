import subprocess
from unittest import mock
import unittest
from helpers import *
import controls
import options
import particles
import goals
import level as level_module
from challenge import CHALLENGES
from tile import Tile
from level import Level
from magic import MonsterFlame
from support import import_folder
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

class FakePad:
    def __init__(self):
        self.buttons, self.axes, self.hat = set(), [0, 0], (0, 0)
    def get_instance_id(self): return 7
    def get_numbuttons(self): return 10
    def get_button(self, button): return button in self.buttons
    def get_numaxes(self): return len(self.axes)
    def get_axis(self, axis): return self.axes[axis]
    def get_numhats(self): return 1
    def get_hat(self, index): return self.hat

class Controller(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()
        self.pad = FakePad()
        self.addCleanup(controls.disconnect, 7)
        with mock.patch('pygame.joystick.Joystick', return_value = self.pad):
            self.send(pygame.JOYDEVICEADDED, device_index = 0)

    def send(self, kind, **details):
        self.game.handle_event(pygame.event.Event(kind, **details))

    def press(self, button):
        self.send(pygame.JOYBUTTONDOWN, button = button)

    def test_stick_and_dpad_move_in_the_right_direction(self):
        for axes, hat, sign in (([0, -1], (0, 0), -1), ([0, 1], (0, 0), 1), ([0, 0], (0, 1), -1), ([0.2, 0.2], (0, 0), 0)):
            before = self.player.pos.copy()
            self.pad.axes, self.pad.hat = axes, hat
            self.frames(10)
            moved = self.player.pos - before
            self.assertEqual((moved.x, (moved.y > 0) - (moved.y < 0)), (0, sign))

    def test_buttons_fight(self):
        self.pad.buttons = {controls.A}
        self.frames()
        self.assertTrue(self.player.attacking)
        self.pad.buttons = {controls.B}
        self.frames()
        self.assertTrue(self.player.dodging())

    def test_right_trigger_casts_thunder(self):
        self.pad.axes = [0, 0, 0, 0, -1, 1]
        self.frames()
        self.assertLess(self.player.energy, PLAYER_ENERGY)

    def test_start_pauses_and_unplugging_pauses(self):
        self.press(controls.START)
        self.assertEqual(self.game.state, 'paused')
        self.press(controls.START)
        self.assertEqual(self.game.state, 'playing')
        self.send(pygame.JOYDEVICEREMOVED, instance_id = 7)
        self.assertEqual(self.game.state, 'paused')
        self.assertFalse(controls.connected())

    def test_whole_game_flow(self):
        self.game.state = 'title'
        self.press(controls.B)
        self.press(controls.BACK) # nothing saved
        self.assertEqual(self.game.state, 'title')
        self.press(controls.START)
        self.assertEqual(self.game.state, 'playing')
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames()
        self.press(controls.X)
        self.assertEqual(self.level.round_number, 1) # too soon
        self.frames(UPGRADE_DELAY)
        self.level.offers[0] = 'max_health'
        self.press(controls.X)
        self.assertEqual((self.level.round_number, self.player.max_health), (2, PLAYER_HEALTH + 30))
        self.player.health = 0
        self.frames()
        self.press(controls.START)
        self.assertEqual(self.level.round_number, 1)

class Volume(GameTest):
    def heard(self):
        return round(pygame.mixer.music.get_volume(), 2), round(self.player.attack_sound.get_volume(), 2)

    def test_mute_and_volume_cover_music_and_sounds_and_are_remembered(self):
        full = self.heard()
        self.assertTrue(all(full))
        self.game.handle_key(pygame.K_m)
        self.assertEqual(self.heard(), (0, 0))
        self.game.handle_key(pygame.K_m)
        self.assertEqual(self.heard(), full)
        for _ in range(5):
            self.game.handle_key(pygame.K_MINUS)
        for now, before in zip(self.heard(), full):
            self.assertAlmostEqual(now, before / 2, delta = 0.02)
        self.game = Game()
        for now, before in zip(self.heard(), full):
            self.assertAlmostEqual(now, before / 2, delta = 0.02)
        for _ in range(20):
            self.game.handle_key(pygame.K_EQUALS)
        self.assertEqual(self.heard(), full)
        for bad in ('loud', -1, 7, None, True):
            highscore.save_volume(bad)
            self.assertEqual(highscore.load_volume(), 1)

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

class Prompts(GameTest):
    def lines(self):
        shown = []
        with mock.patch('ui.UI.banner', lambda ui, title, *lines: shown.extend(lines)):
            self.frames()
        return shown

    def test_every_button_that_is_named_does_what_it_says(self):
        with mock.patch('controls.connected', return_value = True):
            for state, wanted in (('title', {'Start': pygame.K_RETURN, 'RB': pygame.K_s, 'Y': pygame.K_d}),
                                  ('paused', {'Start': pygame.K_p, 'X': pygame.K_h, 'A': pygame.K_o, 'Y': pygame.K_t, 'Back': pygame.K_q})):
                self.game.state = state
                text = '\n'.join(self.lines())
                for name, key in wanted.items():
                    self.assertRegex(text, f'(?i)press {name} ')
                    self.assertEqual(controls.key_for(getattr(controls, name.upper()), state, self.level), key, (state, name))
                self.assertNotIn('Enter', text)
        self.game.state = 'title'
        self.assertIn('Press Enter to start', self.lines())

class PauseScreen(GameTest):
    def test_it_lists_the_upgrades_taken(self):
        self.assertEqual(self.player.upgrades(), '')
        for name in ('strength', 'speed', 'strength'):
            setattr(self.player, name, getattr(self.player, name) + UPGRADES[name][1])
        self.assertEqual(self.player.upgrades(), 'Damage +20% (x2), Speed +12%')

    def test_a_long_list_stays_on_the_screen(self):
        self.game.screen.fill('black')
        self.level.ui.banner('PAUSED', *['upgrade'] * 14)
        bottom = self.game.screen.subsurface((0, HEIGTH - 8, WIDTH, 8))
        self.assertEqual(pygame.mask.from_threshold(bottom, 'white', (60, 60, 60)).count(), 0)
        self.assertGreater(pygame.mask.from_threshold(self.game.screen, 'white', (60, 60, 60)).count(), 1000)

    def test_long_lines_are_split_to_fit(self):
        ui = self.level.ui
        self.assertEqual(ui.wrap('Press P  now'), ['Press P  now'])
        self.assertEqual(ui.wrap(''), [''])
        line = ', '.join(text + ' (x10)' for text, _, _ in UPGRADES.values())
        parts = ui.wrap(line)
        self.assertEqual(' '.join(parts), line)
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(ui.small_font.size(part)[0] < WIDTH for part in parts))

class Interface(GameTest):
    def test_only_hurt_monsters_show_a_bar(self):
        self.open_ground()
        enemy = self.monster('squid', 200, speed = 0)
        shown = []
        self.level.ui.monster_bar = lambda enemy, offset: shown.append(enemy)
        self.level.draw()
        self.assertEqual(shown, [])
        enemy.health -= 1
        self.level.draw()
        self.assertEqual(shown, [enemy])

    def test_arrow_points_to_the_nearest_monster_only_when_none_is_visible(self):
        self.open_ground()
        far = self.monster('squid', 3000, attack_radius = 0)
        self.monster('bamboo', -4000)
        self.frames()
        self.assertIs(self.level.hidden_target(), far)
        # drawn to the right of the player, where the monster is
        x, y = self.player.rect.center - self.level.visible_sprites.offset
        self.game.screen.fill('black')
        self.level.ui.arrow(pygame.math.Vector2(x, y), pygame.math.Vector2(x + 3000, y))
        self.assertEqual(self.game.screen.get_at((int(x) + 76, int(y)))[:3], (232, 67, 63))
        self.monster('spirit', 200)
        self.assertIsNone(self.level.hidden_target())
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.assertIsNone(self.level.hidden_target())

    def test_being_hurt_shakes_the_camera_briefly(self):
        self.open_ground()
        self.frames()
        camera = self.level.visible_sprites
        still = camera.offset.copy()
        self.monster('squid', 50, speed = 0)
        while self.player.health == PLAYER_HEALTH:
            self.frames()
        self.frames()
        self.assertNotEqual(camera.offset, still)
        self.frames(SHAKE_FRAMES)
        self.assertEqual(camera.offset, still)

    def test_screen_edge_pulses_only_at_low_health(self):
        self.open_ground()
        def edge_colours():
            seen = set()
            for _ in range(FPS):
                self.frames()
                seen.add(tuple(self.game.screen.get_at((640, 717))))
            return len(seen)
        self.assertEqual(edge_colours(), 1)
        self.player.health = PLAYER_HEALTH * LOW_HEALTH
        self.assertGreater(edge_colours(), 5)

    def test_moves_are_listed_as_ready_only_when_they_work(self):
        self.open_ground()
        self.assertEqual(self.player.ready(), {'Dodge': True, 'Fire': True, 'Thunder': True, 'Heal': False}) # nothing to heal
        self.player.health = 50
        self.player.dodge()
        self.assertEqual(self.player.ready(), {'Dodge': False, 'Fire': True, 'Thunder': True, 'Heal': True})
        self.player.energy = FIREBALL_COST
        self.frames(FPS)
        self.assertEqual(self.player.ready(), {'Dodge': True, 'Fire': True, 'Thunder': True, 'Heal': False})
        self.player.energy = 0
        self.assertFalse(self.player.ready()['Fire'])

    def test_hits_show_one_number_each_that_fades(self):
        self.open_ground()
        squid = self.monster('squid', 60, speed = 0, attack_radius = 0)
        self.swing()
        self.assertEqual(len(self.level.number_sprites), 1)
        self.frames(60)
        self.assertFalse(self.level.number_sprites)
        squid.stats['attack_radius'] = 200
        for _ in range(FPS * 2):
            self.frames()
            if self.level.number_sprites:
                break
        self.assertEqual(len(self.level.number_sprites), 1) # the player's own damage

class Scores(GameTest):
    def win(self, seconds):
        self.game.level.play_time = seconds
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.level.offers = ['max_health', 'max_energy', 'strength'] # normally random
        return self.level.score

    def test_faster_wins_score_more_and_bonus_counts_once(self):
        first = TIME_BONUS - 100 * TIME_BONUS_LOSS
        self.assertEqual(self.win(100), first)
        self.game.handle_key(pygame.K_1)
        self.level.challenge = None # it would add points too
        self.assertEqual(self.win(9999), first) # carried over, with no bonus for a slow round

    def test_rounds_get_harder_until_the_player_dies(self):
        score = self.win(100)
        self.game.handle_key(pygame.K_1)
        self.assertEqual((self.level.round_number, self.level.score), (2, score))
        enemy = next(e for e in self.level.enemy_sprites if e.name == 'squid' and not e.golden)
        self.assertEqual(enemy.health, round(MONSTERS['squid']['health'] * (1 + ROUND_GROWTH)))
        self.assertEqual(enemy.stats['damage'], round(MONSTERS['squid']['damage'] * (1 + ROUND_DAMAGE_GROWTH)))
        self.assertEqual(MONSTERS['squid']['health'], 100)
        self.player.health = 0
        self.frames()
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual((self.level.round_number, self.level.score), (1, 0))

    def test_later_rounds_are_tougher_and_shuffled(self):
        def monsters(level):
            return sorted((e.name, e.rect.center) for e in level.enemy_sprites)
        first = monsters(self.level)
        self.assertEqual(first, monsters(Level())) # the first round never changes
        home = pygame.math.Vector2(self.player.rect.center)
        for number in (2, 4, 30):
            later = Level(number)
            names = [e.name for e in later.enemy_sprites]
            self.assertEqual(len(names), len(first))
            self.assertGreater(names.count('raccoon'), 2)
            self.assertCountEqual([pos for _, pos in monsters(later)], [pos for _, pos in first])
            if number < 30:
                self.assertTrue(all(home.distance_to(e.rect.center) > RACCOON_DISTANCE - TILESIZE
                                    for e in later.enemy_sprites if e.name in ('raccoon', 'spirit')))

    def test_upgrades_add_up_and_are_lost_on_death(self):
        self.game.handle_key(pygame.K_1)
        self.assertEqual(self.level.round_number, 1) # only after winning
        self.player.weapon_name = 'axe'
        for key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_KP3):
            self.win(100)
            self.game.handle_key(key)
        self.assertEqual((self.level.round_number, self.player.weapon_name), (5, 'axe'))
        self.assertEqual((self.player.health, self.player.max_health), (PLAYER_HEALTH + 30,) * 2)
        self.assertEqual((self.player.energy, self.player.max_energy), (PLAYER_ENERGY + 20,) * 2)
        self.open_ground()
        enemy = self.monster('squid', 60, speed = 0, attack_radius = 0)
        before = enemy.health
        self.swing()
        self.assertEqual(before - enemy.health, round(WEAPONS['axe']['damage'] * 1.4))
        self.player.health = 1
        self.player.heal(999)
        self.assertEqual(self.player.health, PLAYER_HEALTH + 30)
        self.player.energy = 0
        self.frames(FPS)
        self.assertAlmostEqual(self.player.energy, ENERGY_PER_SECOND * (PLAYER_ENERGY + 20) / PLAYER_ENERGY)
        self.player.health = 0
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual((self.player.max_health, self.player.max_energy, self.player.strength), (PLAYER_HEALTH, PLAYER_ENERGY, 1))

    def restart(self):
        self.game = Game()

    def test_progress_survives_closing_the_game_until_death(self):
        self.restart()
        self.assertIsNone(self.game.saved)
        self.game.handle_key(pygame.K_c)
        self.assertEqual(self.game.state, 'title') # nothing to continue
        self.game.handle_key(pygame.K_RETURN)
        self.player.weapon_name = 'lance'
        score = self.win(100)
        self.game.handle_key(pygame.K_3)
        self.restart()
        self.frames()
        self.game.handle_key(pygame.K_c)
        self.assertEqual((self.level.round_number, self.level.score, self.player.weapon_name), (2, score, 'lance'))
        self.assertAlmostEqual(self.player.strength, 1.2)
        self.player.health = 0
        self.frames()
        self.restart()
        self.assertIsNone(self.game.saved)
        self.assertEqual(highscore.load(), score)

    def test_a_short_new_game_keeps_an_older_saved_round(self):
        self.win(100)
        self.game.handle_key(pygame.K_1)
        self.restart()
        self.game.handle_key(pygame.K_RETURN) # a new game, not the saved one
        self.assertEqual(self.level.round_number, 1)
        self.player.health = 0
        self.frames()
        self.game.handle_key(pygame.K_t)
        self.assertEqual(self.game.saved['round'], 2)

    def test_broken_progress_is_ignored(self):
        good = {'round': 2, 'score': 5, 'weapon': 'axe', 'difficulty': 'Normal', 'upgrades': {'max_health': 100, 'max_energy': 60, 'strength': 1.2}}
        highscore.save_progress(good)
        self.assertEqual({**highscore.load_progress()['upgrades'], **good['upgrades']}, highscore.load_progress()['upgrades'])
        self.assertEqual(highscore.load_progress()['upgrades']['luck'], 1) # an older save without luck
        self.assertEqual({**highscore.load_progress(), 'upgrades': good['upgrades']}, good)
        for change in ({'round': 'two'}, {'round': 1}, {'score': None}, {'weapon': 'spoon'}, {'weapon': []}, {'upgrades': None}, {'upgrades': {'luck': 0}},
                       {'upgrades': {'max_health': float('nan'), 'max_energy': 60, 'strength': 1}}):
            highscore.save_progress({**good, **change})
            self.assertIsNone(highscore.load_progress(), change)
        highscore.save_progress([1])
        self.assertIsNone(highscore.load_progress())

    def test_quick_kills_are_worth_more(self):
        def kill():
            enemy = next(e for e in self.level.enemy_sprites if e.name == 'bamboo')
            before = self.level.score
            self.level.hit_enemy(enemy, 999, object(), (0, 0))
            return (self.level.score - before) / MONSTERS['bamboo']['score']
        self.assertEqual([kill() for _ in range(6)], [1, 1.5, 2, 2.5, 3, 3])
        self.player.take_damage = lambda amount: False
        self.frames(FPS * COMBO_TIME // 1000 + 1)
        self.assertEqual([kill(), kill()], [1, 1.5])

    def test_three_different_upgrades_are_offered_and_do_not_change(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames()
        offers = list(self.level.offers)
        self.assertEqual(len(set(offers)), UPGRADES_OFFERED)
        self.frames(UPGRADE_DELAY)
        self.assertEqual(self.level.offers, offers)
        self.game.handle_key(pygame.K_2)
        self.assertAlmostEqual(getattr(self.player, offers[1]), UPGRADES[offers[1]][1] + UPGRADES[offers[1]][2])

    def test_a_new_player_has_the_starting_values(self):
        for name, (_, _, start) in UPGRADES.items():
            self.assertEqual(getattr(self.player, name), start, name)

    def test_speed_dodge_and_luck_upgrades_work(self):
        self.open_ground()
        def walked():
            before = self.player.pos.x
            self.hold(pygame.K_LEFT)
            self.frames(20)
            self.hold()
            self.frames()
            return before - self.player.pos.x
        slow = walked()
        self.player.speed += UPGRADES['speed'][1]
        self.assertGreater(walked(), slow)

        self.player.dodge_rate = 2
        self.player.dodge()
        self.frames(int(FPS * DODGE_COOLDOWN / 2000) + 2)
        self.assertTrue(self.player.can_dodge())

        bamboo = [e for e in self.level.enemy_sprites if e.name == 'bamboo']
        with mock.patch('level.random', return_value = MONSTERS['bamboo']['drop'] * 1.4):
            self.level.hit_enemy(bamboo[0], 999, object(), (0, 0))
            self.assertFalse(self.level.pickup_sprites)
            self.player.luck += UPGRADES['luck'][1]
            self.level.hit_enemy(bamboo[1], 999, object(), (0, 0))
            self.assertTrue(self.level.pickup_sprites)

    def test_best_score_is_kept(self):
        best = self.win(10)
        self.assertEqual(highscore.load(), best)
        self.assertFalse(highscore.submit(best - 1))
        self.assertEqual(highscore.load(), best)

    def test_broken_save_file_is_ignored(self):
        for text in ('not json', '[]', '{"best_score": null}'):
            with open(highscore.PATH, 'w') as file:
                file.write(text)
            self.assertEqual(highscore.load(), 0)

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
        for _ in range(10):
            self.cast(pygame.K_e)
            self.frames()
        self.assertLess(self.player.energy, FIREBALL_COST)
        self.frames(FPS * 20)
        self.assertEqual(self.player.energy, PLAYER_ENERGY)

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

class Hints(GameTest):
    def test_each_shows_when_useful_until_tried(self):
        self.open_ground()
        self.assertEqual(self.level.hint(), 'Arrows or WASD to move')
        self.hold(pygame.K_LEFT)
        self.frames(2)
        self.hold()
        self.assertIsNone(self.level.hint())
        squid = self.monster('squid', 200, speed = 0, attack_radius = 0)
        self.frames(2)
        self.assertEqual(self.level.hint(), 'Space attacks')
        squid.winding_up = True
        self.assertIn('Shift dodges', self.level.hint())
        self.player.health = 40
        self.assertEqual(self.level.hint(), 'R heals')
        self.player.cast_heal()
        self.player.dodge()
        self.player.start_attack()
        self.player.energy = FIREBALL_COST
        self.assertEqual(self.level.hint(), 'E throws a fireball')
        self.player.cast_fireball()
        self.assertIsNone(self.level.hint())

    def test_controller_names_and_later_rounds(self):
        with mock.patch('controls.connected', return_value = True):
            self.assertEqual(self.level.hint(), 'Left stick to move')
        self.level.round_number = 2
        self.assertIsNone(self.level.hint())

class Help(GameTest):
    def test_it_opens_from_title_and_pause_and_returns(self):
        self.game.handle_key(pygame.K_h)
        self.assertEqual(self.game.state, 'playing') # not in a fight
        for state in ('title', 'paused'):
            self.game.state = state
            for close in (pygame.K_h, pygame.K_ESCAPE, pygame.K_RETURN):
                self.game.handle_key(pygame.K_h)
                self.frames()
                self.assertEqual(self.game.state, 'help')
                if close == pygame.K_h: # shows the second page first
                    self.game.handle_key(close)
                    self.frames()
                    self.assertEqual((self.game.state, self.game.help_page), ('help', 2))
                self.game.handle_key(close)
                self.assertEqual(self.game.state, state)
        self.assertEqual(controls.key_for(controls.X, 'title', self.level), pygame.K_h)

    def test_every_monster_has_a_tip_that_fits(self):
        self.assertEqual(set(MONSTER_TIPS), set(MONSTERS))
        for _, tip in MONSTER_TIPS.values():
            self.assertLess(200 + self.level.ui.small_font.size(tip)[0], WIDTH)

    def test_the_second_page_fits(self):
        width = lambda text: self.level.ui.small_font.size(text)[0]
        self.assertLess(max(500 + width(trait) for trait in WEAPON_TRAITS.values()), WIDTH)
        self.assertLess(max(width(tip) for tip in MOVE_TIPS), WIDTH - 80)

class Runs(GameTest):
    def test_only_the_best_are_kept_in_order(self):
        self.assertEqual(highscore.load_runs(), [])
        self.assertIsNone(highscore.record_run(0, 1, 'Normal'))
        places = [highscore.record_run(score, 1, 'Hard') for score in (300, 500, 100, 500, 200, 50, 400)]
        self.assertEqual(places, [1, 1, 3, 2, 4, None, 3])
        self.assertEqual([run[0] for run in highscore.load_runs()], [500, 500, 400, 300, 200])

    def test_dying_records_a_run_once(self):
        self.level.score = 700
        self.player.health = 0
        self.frames(5)
        self.assertEqual(highscore.load_runs(), [[700, 1, 'Normal']])
        self.assertIn('Number 1 of your best runs', self.level.result)

    def test_page_opens_and_broken_lists_are_ignored(self):
        for runs in (None, 'x', [1], [[1, 2]], [['a', 1, 'Easy']], [[5, 1, 'Silly']], [[5, 1, []]], {'a': 1}):
            highscore._write(runs = runs)
            self.assertEqual(highscore.load_runs(), [], runs)
        self.game.state = 'title'
        for runs in ([], [[5, 1, 'Easy']] * 5):
            highscore._write(runs = runs)
            self.game.handle_key(pygame.K_s)
            self.frames()
            self.assertEqual(self.game.state, 'scores')
            self.game.handle_key(pygame.K_s)
            self.assertEqual(self.game.state, 'title')

class SaveFileUse(GameTest):
    def test_no_screen_reads_the_file_every_frame(self):
        self.game.state = 'title'
        for keys in ((), (pygame.K_s,), (pygame.K_s, pygame.K_h), (pygame.K_h, pygame.K_RETURN), (pygame.K_p,)):
            for key in keys:
                self.game.handle_key(key)
            self.frames()
            with mock.patch('highscore._read', side_effect = AssertionError(self.game.state)):
                self.frames(3)

class Totals(GameTest):
    def test_kills_add_up_over_games_and_count_once(self):
        for expected in (2, 4):
            for name in ('squid', 'bamboo'):
                enemy = next(e for e in self.level.enemy_sprites if e.name == name)
                self.level.hit_enemy(enemy, 999, object(), (0, 0))
            self.player.health = 0
            self.frames(5)
            totals = highscore.load_totals()
            self.assertEqual((totals['squid'], sum(totals.values())), (expected // 2, expected))
            self.game.handle_key(pygame.K_RETURN)

    def test_leaving_a_round_early_counts_its_kills_once(self):
        def defeat():
            self.level.hit_enemy(next(iter(self.level.enemy_sprites)), 999, object(), (0, 0))
        defeat()
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_t) # asks first
        self.game.handle_key(pygame.K_t)
        self.assertEqual(sum(highscore.load_totals().values()), 1)
        self.game.handle_key(pygame.K_RETURN)
        defeat()
        with mock.patch('pygame.quit'), self.assertRaises(SystemExit):
            self.game.handle_event(pygame.event.Event(pygame.QUIT))
        self.assertEqual(sum(highscore.load_totals().values()), 2)
        self.player.health = 0
        self.frames(3)
        self.assertEqual(sum(highscore.load_totals().values()), 2)

    def test_broken_totals_are_ignored(self):
        for totals in (None, [], {'squid': 'many', 'bamboo': -4}):
            highscore._write(totals = totals)
            self.assertEqual(sum(highscore.load_totals().values()), 0)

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

class Saving(GameTest):
    def test_a_crash_while_saving_keeps_the_old_file(self):
        highscore.submit(500)
        with mock.patch('json.dump', side_effect = KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            highscore.submit(900)
        self.assertEqual(highscore.load(), 500)
        highscore.submit(900)
        self.assertEqual(highscore.load(), 900)
        self.assertEqual(os.listdir(os.path.dirname(highscore.PATH)), ['savegame.json'])

    def test_a_refused_write_does_not_stop_the_game(self):
        with mock.patch('os.replace', side_effect = PermissionError):
            highscore.submit(500)
        self.assertEqual(highscore.load(), 0)

class Announcement(GameTest):
    def test_each_round_is_announced_briefly(self):
        for number, words in ((1, 'Defeat all 35'), (3, 'giant raccoon')):
            level = self.game.level = Level(number)
            shown = []
            level.ui.announce = lambda title, lines, strength: shown.append((title, ' '.join(lines), strength))
            self.frames(ANNOUNCE_FRAMES + 30)
            self.assertEqual(len(shown), ANNOUNCE_FRAMES)
            self.assertEqual(shown[0][0], f'ROUND {number}')
            self.assertIn(words, shown[0][1])
            self.assertEqual(shown[0][2], 1)
            self.assertLess(shown[-1][2], 0.05)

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

class BackToTitle(GameTest):
    def test_from_pause_the_saved_round_can_be_continued(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.game.handle_key(pygame.K_1)
        self.game.handle_key(pygame.K_t)
        self.assertEqual(self.game.state, 'playing') # not in the middle of a round
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_t)
        self.frames()
        self.assertEqual((self.game.state, self.level.round_number), ('title', 1))
        before = gameclock.now()
        self.frames(10)
        self.assertGreater(gameclock.now(), before) # the clock runs again
        self.game.handle_key(pygame.K_c)
        self.assertEqual((self.game.state, self.level.round_number), ('playing', 2))

    def test_after_dying_it_shows_the_new_best_score(self):
        self.level.score = 700
        self.player.health = 0
        self.frames()
        self.assertEqual(controls.key_for(controls.BACK, self.game.state, self.level), pygame.K_t)
        self.game.handle_key(pygame.K_t)
        self.assertEqual((self.game.state, self.game.best, self.game.saved), ('title', 700, None))
        self.assertFalse(self.level.lost())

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
            with mock.patch('level.random', return_value = roll):
                self.level.hit_enemy(enemy, 999, object(), (0, 0))
            self.assertEqual([item.kind for item in self.level.pickup_sprites], kinds, (name, roll))
            self.level.draw() # on the map too
            self.level.pickup_sprites.empty()

class Power(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()

    def test_a_star_adds_damage_for_a_while_but_not_while_paused(self):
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

class Options(GameTest):
    def test_each_can_be_switched_off_and_is_remembered(self):
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_o)
        for button in (controls.X, controls.A, controls.B, controls.Y):
            self.game.handle_key(controls.key_for(button, 'options', self.level))
        self.frames()
        gameclock.resume()
        self.game = Game()
        self.assertEqual([options.on(name) for name in options.NAMES], [False] * 4)
        self.game.handle_key(pygame.K_RETURN)
        self.assertIsNone(self.level.hint())
        self.open_ground()
        self.monster('squid', 50, speed = 0)
        while self.player.health == PLAYER_HEALTH:
            self.frames()
        looks = set()
        for _ in range(20):
            looks.add(self.player.image.get_alpha())
            self.assertEqual(self.level.visible_sprites.shake, 0)
            self.frames()
        self.assertEqual(looks, {150}) # see-through, but steady

    def test_music_goes_off_without_the_other_sounds(self):
        music = pygame.mixer.music
        self.assertAlmostEqual(music.get_volume(), MUSIC_VOLUME, 1)
        self.game.state = 'title'
        for key in (pygame.K_o, pygame.K_4):
            self.game.handle_key(key)
        self.assertEqual(music.get_volume(), 0)
        self.assertGreater(self.player.attack_sound.get_volume(), 0)
        self.game.handle_key(pygame.K_MINUS)
        self.assertEqual(music.get_volume(), 0) # changing the volume does not bring it back
        self.game.handle_key(pygame.K_4)
        self.assertGreater(music.get_volume(), 0)

    def test_page_closes_and_broken_choices_are_ignored(self):
        self.game.state = 'title'
        self.game.handle_key(pygame.K_o)
        self.frames()
        self.game.handle_key(pygame.K_1)
        self.assertFalse(options.on('shake'))
        self.game.handle_key(pygame.K_1)
        self.assertTrue(options.on('shake'))
        self.game.handle_key(pygame.K_o)
        self.assertEqual(self.game.state, 'title')
        for off in (None, 'shake', [1, []], ['nonsense'], {}):
            highscore._write(off = off)
            options.load()
            self.assertTrue(all(options.on(name) for name in options.NAMES), off)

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

    def test_tab_hides_it_until_pressed_again(self):
        from minimap import MiniMap
        self.addCleanup(setattr, MiniMap, 'shown', True)
        self.game.handle_key(pygame.K_TAB)
        with mock.patch.object(MiniMap, 'draw') as draw:
            self.frames()
            self.game.level = Level(2)
            self.frames()
            draw.assert_not_called()
            self.game.handle_key(pygame.K_TAB)
            self.frames()
            draw.assert_called_once()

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

class Challenges(GameTest):
    def start(self, number):
        self.game.level = Level(number)
        self.player.luck = 0
        return self.level

    def win(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.level.finish()
        return self.level.score - round(TIME_BONUS - int(self.level.play_time) * TIME_BONUS_LOSS)

    def test_the_first_round_has_none_and_then_they_take_turns(self):
        self.assertIsNone(self.level.challenge)
        texts = [Level(number).challenge.text for number in range(2, 2 + len(CHALLENGES) + 1)]
        self.assertEqual(len(set(texts)), len(CHALLENGES))
        self.assertEqual(texts[0], texts[-1])

    def test_each_can_be_met_and_missed(self):
        def hurt():
            for _ in range(6):
                self.player.hurt_time = None
                self.player.take_damage(1)
        def dodge():
            for _ in range(3):
                self.player.dodge_rewarded = False
                self.player.avoid()
        def defeat():
            for enemy in self.level.enemy_sprites.sprites()[:3]:
                self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
            self.level.score = 0
        def dawdle():
            self.level.play_time = 301
        def finish():
            for swing in range(30): # every third is one
                self.player.start_attack()
                self.player.attack_time += swing # no two at the same moment
                self.player.landed()
                self.player.landed() # a second monster in one swing does not count
                self.assertEqual(self.player.finishers, (swing + 1) // 3)
        def give_back():
            self.player.returned_flames = 3
        for number, change in enumerate((hurt, dodge, lambda: self.player.cast_fireball(), defeat, dawdle, finish, give_back), 2):
            self.start(number)
            before = self.level.challenge.met()
            self.assertEqual(self.win(), CHALLENGE_BONUS * before, number)
            self.start(number)
            change()
            self.assertEqual(self.level.challenge.met(), not before, number)
            self.assertIn('done' if not before else 'missed', self.level.challenge.describe())
            self.assertEqual(self.win(), CHALLENGE_BONUS * (not before), number)

    def test_the_screen_shows_how_it_is_going(self):
        def progress(number, **counts):
            level = self.start(number)
            for name, value in counts.items():
                setattr(level if hasattr(level, name) else self.player, name, value)
            with mock.patch.object(level.ui, 'draw', wraps = level.ui.draw) as draw:
                self.frames()
            return draw.call_args.args[-1]
        self.assertIsNone(progress(1))
        self.assertEqual(progress(2, hits_taken = 5), ('HITS 5 OF 5', 'white'))
        self.assertEqual(progress(2, hits_taken = 6), ('CHALLENGE MISSED', '#777777'))
        self.assertEqual(progress(3, dodged_attacks = 2), ('DODGED 2 OF 3', 'white'))
        self.assertEqual(progress(3, dodged_attacks = 4), ('DODGED 3 OF 3', '#9dff7a'))
        self.assertEqual(progress(4), ('NO SPELLS', 'white'))
        self.assertEqual(progress(5, best_combo = 2), ('QUICK KILLS 0 OF 3', 'white')) # those are over
        self.assertEqual(progress(5, best_combo = 3), ('QUICK KILLS 3 OF 3', '#9dff7a'))
        self.assertEqual(progress(6, play_time = 61.5), ('TIME 3:59', 'white'))
        self.assertEqual(progress(7, finishers = 4), ('FINISHERS 4 OF 10', 'white'))
        self.assertEqual(progress(8, returned_flames = 5), ('RETURNED 3 OF 3', '#9dff7a'))
        self.assertEqual(progress(6, play_time = 300.5), ('CHALLENGE MISSED', '#777777'))

    def test_it_is_shown_while_paused(self):
        self.start(4)
        self.game.handle_key(pygame.K_p)
        with mock.patch.object(self.level.ui, 'banner') as banner:
            self.frames()
        self.assertIn('Challenge: Cast no spells', banner.call_args.args)

class Summary(GameTest):
    def test_it_tells_how_the_round_went_and_fits(self):
        self.player.take_damage(1)
        self.assertEqual(self.level.summary(), ['1 hit taken - 0 attacks dodged - 0 monsters in a row'])
        enemies = self.level.enemy_sprites.sprites()
        for enemy in enemies[:2]:
            self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        self.player.health = 0
        self.assertEqual(self.level.summary(), [f'{len(enemies) - 2} monsters left in round 1', '1 hit taken - 0 attacks dodged - 2 monsters in a row'])
        self.assertTrue(set(self.level.summary()) <= set(self.level.finish()))

    def test_the_longest_end_screen_fits(self):
        self.game.level = Level(3)
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.level.offers = ['max_health', 'dodge_rate', 'luck']
        with mock.patch.object(controls, 'connected', lambda: True), mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        heading, *lines = banner.call_args.args
        self.assertIn('On a controller: X, A or B', lines)
        ui = self.level.ui
        height = ui.big_font.get_height() + 16 + sum(ui.small_font.get_height() + 16 for line in lines for part in ui.wrap(line))
        self.assertLess(height, HEIGTH - 40)

class Mix(GameTest):
    def test_late_rounds_keep_every_kind(self):
        def mix(number):
            return sorted(e.name for e in Level(number).enemy_sprites)
        self.assertNotEqual(mix(PROMOTED_ROUNDS), mix(PROMOTED_ROUNDS + 1))
        for number in (PROMOTED_ROUNDS + 1, PROMOTED_ROUNDS + 2, 30):
            self.assertEqual(set(mix(number)), set(MONSTERS))
            self.assertEqual(mix(number), mix(PROMOTED_ROUNDS + 1))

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

class SpiritBoss(GameTest):
    def test_bosses_take_turns(self):
        self.assertEqual([Level(n).boss and Level(n).boss.name for n in (1, 3, 4, 6, 9, 12, 18, 36)],
                         [None, 'raccoon', None, 'spirit', 'bamboo', 'raccoon', 'bamboo', 'bamboo'])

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

class Difficulty(GameTest):
    def choose(self, name):
        self.game.state = 'title'
        while self.game.difficulty != name:
            self.game.handle_key(pygame.K_d)
        self.game.handle_key(pygame.K_RETURN)

    def test_it_changes_monsters_and_points(self):
        for name, (toughness, reward) in DIFFICULTIES.items():
            self.choose(name)
            squid = next(e for e in self.level.enemy_sprites if e.name == 'squid')
            self.assertEqual(squid.stats['health'], round(100 * toughness), name)
            self.assertEqual(squid.stats['damage'], round(20 * toughness), name)
            self.level.hit_enemy(squid, 999, object(), (0, 0))
            self.assertEqual(self.level.score, round(100 * reward), name)

    def test_it_lasts_through_rounds_restarts_and_deaths(self):
        self.choose('Hard')
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.game.handle_key(pygame.K_1)
        self.assertEqual(self.level.difficulty, 'Hard')
        self.game = Game()
        self.assertEqual(self.game.difficulty, 'Hard')
        self.game.handle_key(pygame.K_d) # choosing for a new game leaves the saved one alone
        self.assertEqual(self.game.difficulty, 'Easy')
        self.game.handle_key(pygame.K_c)
        self.assertEqual((self.level.round_number, self.level.difficulty), (2, 'Hard'))
        self.player.health = 0
        self.frames()
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual((self.level.round_number, self.level.difficulty), (1, 'Hard'))

    def test_unknown_values_are_ignored(self):
        good = {'round': 2, 'score': 5, 'weapon': 'axe', 'upgrades': {}}
        highscore.save_progress(good)
        self.assertEqual(highscore.load_progress()['difficulty'], 'Normal') # an older save
        for value in ('Silly', None, []):
            highscore.save_difficulty(value)
            self.assertEqual(highscore.load_difficulty(), 'Normal')
            highscore.save_progress({**good, 'difficulty': value})
            self.assertIsNone(highscore.load_progress())

class GameLoop(GameTest):
    def test_title_waits_for_enter(self):
        self.game.state = 'title'
        start = self.player.rect.center
        self.hold(pygame.K_LEFT)
        self.frames(20)
        self.assertEqual(self.player.rect.center, start)
        self.game.handle_key(pygame.K_RETURN)
        self.frames(20)
        self.assertNotEqual(self.player.rect.center, start)

    def test_pause_stops_timers(self):
        self.player.start_attack()
        self.game.handle_key(pygame.K_p)
        self.frames(120)
        self.assertTrue(self.player.attacking)
        self.game.handle_key(pygame.K_p)
        self.frames(60)
        self.assertFalse(self.player.attacking)

    def test_losing_focus_pauses_only_a_running_game(self):
        lost = pygame.event.Event(pygame.WINDOWFOCUSLOST)
        self.game.handle_event(lost)
        self.assertEqual(self.game.state, 'paused')
        self.game.handle_event(lost)
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key = pygame.K_p))
        self.assertEqual(self.game.state, 'playing')
        self.player.health = 0
        self.game.handle_event(lost)
        self.assertEqual(self.game.state, 'playing')
        self.game.state = 'title'
        self.game.handle_event(lost)
        self.assertEqual(self.game.state, 'title')

    def test_music_stops_while_paused(self):
        def moved():
            before = pygame.mixer.music.get_pos()
            pygame.time.wait(120)
            return pygame.mixer.music.get_pos() != before
        self.assertTrue(moved())
        self.game.handle_key(pygame.K_p)
        self.assertFalse(moved())
        self.game.handle_key(pygame.K_p)
        self.assertTrue(moved())

    def test_q_quits_only_while_paused(self):
        pygame.event.clear()
        self.game.handle_key(pygame.K_q)
        self.assertFalse(pygame.event.peek(pygame.QUIT))
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_q)
        self.assertTrue(pygame.event.peek(pygame.QUIT))
        pygame.event.clear()

    def test_f11_asks_for_fullscreen_and_survives_a_refusal(self):
        with mock.patch('pygame.display.toggle_fullscreen', side_effect = pygame.error) as toggle:
            self.game.handle_key(pygame.K_F11)
        toggle.assert_called_once()
        self.frames()

    def test_winning_and_playing_again(self):
        total = len(self.level.enemy_sprites)
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(5)
        self.assertTrue(self.level.won())
        self.game.handle_key(pygame.K_1)
        self.assertTrue(self.level.won()) # too soon: it could be meant as a weapon choice
        self.frames(UPGRADE_DELAY)
        self.game.handle_key(pygame.K_1)
        self.assertEqual(len(self.level.enemy_sprites), total)

    def test_dying_waits_for_enter(self):
        self.player.health = 0
        level = self.level
        self.frames(FPS * 5)
        self.assertIs(self.level, level)
        self.game.handle_key(pygame.K_p)
        self.assertEqual(self.game.state, 'playing')
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual(self.player.health, PLAYER_HEALTH)

    def test_weapon_is_put_away_on_victory(self):
        self.player.start_attack()
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames()
        self.assertIsNone(self.player.weapon)

class PauseFreeze(unittest.TestCase):
    def test_pausing_while_sounds_end_does_not_freeze(self):
        # in its own process, because a freeze can only be stopped from outside
        folder = os.path.dirname(os.path.abspath(__file__))
        script = '''if True:
            import helpers, pygame, time
            game = helpers.Game()
            game.state = 'playing'
            short = pygame.mixer.Sound(buffer = bytes(400)) # one ends all the time
            end = time.monotonic() + 3
            while time.monotonic() < end:
                short.play()
                game.pause()
                game.resume()
            print('finished')'''
        try:
            result = subprocess.run([sys.executable, '-c', script], cwd = folder, capture_output = True, text = True, timeout = 40)
        except subprocess.TimeoutExpired:
            self.fail('the game froze')
        self.assertIn('finished', result.stdout, result.stderr)

class NoSpeakers(unittest.TestCase):
    def test_the_game_starts_without_an_audio_device(self):
        code = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code')
        script = 'import main; game = main.Game(); game.handle_key(13); game.frame(); print("started")'
        missing = dict(os.environ, SDL_AUDIODRIVER = 'none-such', PYTHONPATH = code)
        result = subprocess.run([sys.executable, '-c', script], env = missing, capture_output = True, text = True)
        self.assertIn('started', result.stdout, result.stderr)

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

class ComboTimer(GameTest):
    def test_the_bar_shrinks_until_the_combo_ends(self):
        self.open_ground()
        self.assertEqual(self.level.combo_left(), 0)
        for enemy in self.level.enemy_sprites.sprites()[:2]:
            self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        self.assertEqual(self.level.combo_left(), 1)
        with mock.patch.object(self.level.ui, 'combo_bar', wraps = self.level.ui.combo_bar) as bar:
            self.frames(FPS)
            shares = [call.args[1] for call in bar.call_args_list]
            self.assertEqual(shares, sorted(shares, reverse = True))
            self.assertAlmostEqual(shares[-1], 1 - 1000 / COMBO_TIME, 1)
            self.game.handle_key(pygame.K_p)
            left = self.level.combo_left()
            self.frames(FPS)
            self.assertEqual(self.level.combo_left(), left) # stands still while paused
            self.game.handle_key(pygame.K_p)
            self.frames(FPS * 5)
            bar.reset_mock()
            self.frames()
            bar.assert_not_called()
        self.assertEqual(self.level.combo_left(), 0)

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

class FastestWin(GameTest):
    def win(self, seconds, difficulty = 'Normal'):
        self.game.level = Level(1, 0, difficulty)
        self.level.play_time = seconds
        self.level.enemy_sprites.empty()
        return self.level.finish()[0]

    def test_only_a_quicker_win_on_the_same_difficulty_counts(self):
        self.assertEqual(self.win(200.9), 'Time 3:20 - your fastest - bonus 2000')
        self.assertEqual(self.win(200), 'Time 3:20 - bonus 2000')
        self.assertIn('your fastest', self.win(300, 'Hard'))
        self.assertIn('your fastest', self.win(65))
        self.assertEqual(highscore.load_fastest(), {'Normal': 65, 'Hard': 300})
        self.game.state = 'title'
        self.game.handle_key(pygame.K_s)
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        self.assertIn('Fastest win: Normal 1:05 - Hard 5:00', banner.call_args.args)

    def test_dying_sets_no_time(self):
        self.level.play_time = 10
        self.player.health = 0
        self.level.finish()
        self.assertEqual(highscore.load_fastest(), {})

    def test_broken_times_are_ignored(self):
        for times in (None, 'x', [1], {'Normal': 'x'}, {'Normal': -1}, {'Normal': None}, {'Silly': 5}):
            highscore._write(fastest = times)
            self.assertEqual(highscore.load_fastest(), {}, times)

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

class Points(GameTest):
    def test_a_kill_shows_the_points_it_gave(self):
        shown = []
        class Number(particles.FloatingNumber):
            def __init__(number, amount, *rest):
                shown.append(amount)
                super().__init__(amount, *rest)
        self.game.level = Level(1, 0, 'Hard')
        squids = [enemy for enemy in self.level.enemy_sprites if enemy.name == 'squid'][:2]
        with mock.patch('level.FloatingNumber', Number):
            for squid in squids:
                squid.alert = True
                self.level.hit_enemy(squid, 1, object(), (0, 0))
                before = self.level.score
                self.level.hit_enemy(squid, 10 ** 6, object(), (0, 0))
                self.assertIn(f'+{self.level.score - before}', shown)
        self.assertEqual([text for text in shown if type(text) is str], ['+150', '+225'])

class Leaving(GameTest):
    def setUp(self):
        super().setUp()
        self.level.hit_enemy(self.level.enemy_sprites.sprites()[0], 10 ** 6, object(), (0, 0))
        self.game.handle_key(pygame.K_p)

    def title(self):
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        return banner.call_args.args[0]

    def test_a_round_with_progress_is_left_only_after_a_second_press(self):
        level = self.level
        self.game.handle_key(pygame.K_t)
        self.assertEqual(self.title(), 'LEAVE THIS ROUND?')
        self.assertIs(self.level, level)
        self.game.handle_key(pygame.K_t)
        self.assertEqual(self.game.state, 'title')

    def test_quitting_asks_too_and_another_key_takes_it_back(self):
        pygame.event.clear()
        for key in (pygame.K_q, pygame.K_t, pygame.K_q): # each asks anew
            self.game.handle_key(key)
            self.assertFalse(pygame.event.peek(pygame.QUIT))
        self.game.handle_key(pygame.K_m)
        self.assertEqual(self.title(), 'PAUSED')
        self.game.handle_key(pygame.K_q)
        self.game.handle_key(pygame.K_q)
        self.assertTrue(pygame.event.peek(pygame.QUIT))
        pygame.event.clear()

    def test_continuing_goes_straight_back_to_the_game(self):
        self.game.handle_key(pygame.K_q)
        self.game.handle_key(pygame.K_p)
        self.assertEqual(self.game.state, 'playing')

class Preview(GameTest):
    def test_it_matches_the_round_that_follows(self):
        for number in range(1, 13):
            level, text = Level(number), level_module.preview(number)
            self.assertEqual('night' in text, level.night)
            self.assertEqual('rain' in text, level.rain)
            self.assertEqual('fog' in text, level.fog)
            self.assertEqual('giant' in text, bool(level.boss))
            if level.boss:
                self.assertIn(level.boss.name, text)
        self.assertEqual(level_module.preview(2), '')
        self.assertEqual(level_module.preview(12), 'night, giant raccoon')

    def test_it_is_shown_with_the_upgrades(self):
        self.game.level = Level(2)
        self.level.enemy_sprites.empty()
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames(UPGRADE_DELAY + 1)
        self.assertIn('Choose an upgrade for round 3 (giant raccoon)', banner.call_args.args)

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

class ComboEnergy(GameTest):
    def test_only_kills_soon_after_another_give_energy(self):
        self.player.energy = 0
        def kill():
            before = self.player.energy
            self.level.hit_enemy(self.level.enemy_sprites.sprites()[-1], 10 ** 6, object(), (0, 0))
            return self.player.energy - before
        self.assertEqual([kill(), kill(), kill()], [0, COMBO_ENERGY, COMBO_ENERGY])
        self.level.last_kill -= COMBO_TIME
        self.assertEqual(kill(), 0)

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

class BetterHealing(GameTest):
    def test_leaves_and_the_spell_give_more(self):
        self.game.level = self.level.next_round('mending')
        for heal, share in ((lambda: HealingLeaf((0, 0), []).give(self.player), LEAF_HEALING), (self.player.cast_heal, HEAL_AMOUNT)):
            self.player.health = 1
            heal()
            self.assertEqual(self.player.health, 1 + round(PLAYER_HEALTH * share * 1.4))
        self.assertIn('Healing +40%', self.player.upgrades())

class Swapping(GameTest):
    def win(self, score):
        self.level.score = score
        self.level.play_time = 10 ** 6 # no bonus
        self.level.enemy_sprites.empty()
        self.frames(UPGRADE_DELAY + 1)

    def test_it_costs_points_and_works_once(self):
        self.win(SWAP_COST + 5)
        before = list(self.level.offers)
        self.game.handle_key(pygame.K_4)
        self.assertFalse(set(before) & set(self.level.offers))
        self.assertEqual((len(self.level.offers), self.level.score), (UPGRADES_OFFERED, 5))
        self.assertIn('Score 5', self.level.finish())
        self.level.score = 5000
        after = list(self.level.offers)
        self.game.handle_key(pygame.K_4)
        self.assertEqual((self.level.offers, self.level.score), (after, 5000))
        self.game.handle_key(pygame.K_1)
        self.assertEqual((self.level.round_number, self.level.score), (2, 5000))

    def test_it_needs_enough_points(self):
        self.win(SWAP_COST - 1)
        before = list(self.level.offers)
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        self.assertFalse([line for line in banner.call_args.args if 'three others' in line])
        self.game.handle_key(controls.key_for(controls.Y, 'playing', self.level))
        self.assertEqual((self.level.offers, self.level.score), (before, SWAP_COST - 1))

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

class Grades(GameTest):
    def test_hits_time_and_the_challenge_count(self):
        self.game.level = Level(2) # its challenge: at most 5 hits
        for hits, seconds, grade in ((0, 0, 'S'), (2, 240, 'S'), (3, 0, 'A'), (0, 241, 'A'), (3, 241, 'B'), (0, 361, 'B'), (6, 0, 'C'), (50, 900, 'C')):
            self.player.hits_taken, self.level.play_time = hits, seconds
            self.assertEqual(self.level.grade(), grade, (hits, seconds))
        self.game.level = Level(3) # dodge three attacks
        self.assertEqual(self.level.grade(), 'A')
        self.player.dodged_attacks = 3
        self.assertEqual(self.level.grade(), 'S')

    def test_the_first_round_has_no_challenge_to_miss(self):
        self.level.enemy_sprites.empty()
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        self.assertEqual(banner.call_args.args[0], 'VICTORY - GRADE S')

class Goals(GameTest):
    def end(self, number = 1, difficulty = 'Normal', won = True, **counts):
        level = self.game.level = Level(number, 0, difficulty)
        for name, value in counts.items():
            setattr(level if hasattr(level, name) else level.player, name, value)
        if won:
            level.enemy_sprites.empty()
        else:
            level.player.health = 0
        return level.finish()

    def test_each_is_reached_once_by_the_right_round(self):
        self.end(won = False)
        self.assertEqual(goals.reached(), [])
        for options, names in ((dict(hits_taken = 9), {'win'}), (dict(number = 3, hits_taken = 9), {'boss'}), (dict(), {'untouched'}),
                               (dict(number = 2, hits_taken = 1), {'grade'}), (dict(won = False, best_combo = 5), {'combo'}),
                               (dict(won = False, returned_flames = 5), {'flames'}), (dict(number = 5, hits_taken = 9), {'round5'}),
                               (dict(number = 3, difficulty = 'Hard', hits_taken = 9), {'hard'}), (dict(number = 10, hits_taken = 9), {'round10'}),
                               (dict(won = False, kills = {'squid': 1000}), {'total'})):
            before = set(goals.reached())
            lines = [line for line in self.end(**options) if line.startswith('Goal reached')]
            self.assertEqual(set(goals.reached()) - before, names)
            self.assertEqual(len(lines), 1)
            self.assertFalse([line for line in self.end(**options) if line.startswith('Goal reached')]) # not again
        self.assertEqual(goals.reached(), list(goals.GOALS))

    def test_the_page_opens_from_the_title_and_ignores_broken_lists(self):
        for saved, count in ((None, 0), ('win', 0), ([1, 'silly', 'win'], 1), (list(goals.GOALS), len(goals.GOALS))):
            highscore._write(goals = saved)
            self.game.state = 'title'
            for key in (pygame.K_g, controls.key_for(controls.LB, 'goals', self.level)):
                self.game.handle_key(key)
                self.frames()
                self.assertEqual(len(self.game.goals), count)
            self.assertEqual(self.game.state, 'title')
        for text, _ in goals.GOALS.values():
            self.assertLess(270 + self.level.ui.small_font.size(text)[0], WIDTH)

class Window(GameTest):
    def test_the_mouse_pointer_is_hidden_only_while_playing(self):
        for state, visible in (('playing', False), ('paused', True), ('playing', False), ('title', True)):
            self.game.state = state
            self.frames(2)
            self.assertEqual(bool(pygame.mouse.get_visible()), visible, state)

    def test_the_window_has_the_player_as_its_icon(self):
        with mock.patch('pygame.display.set_icon') as icon:
            game = Game()
        icon.assert_called_once_with(game.level.player.image)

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

class RandomInput(GameTest):
    def test_no_sequence_of_keys_breaks_the_game(self):
        r = random.Random(1)
        keys = [getattr(pygame, 'K_' + name) for name in 'a c d e f g h m o p r s t w 1 2 3 SPACE RETURN ESCAPE TAB LSHIFT MINUS EQUALS'.split()]
        states = set()
        for frame in range(1500):
            if frame % 8 == 0:
                self.hold(*r.sample(keys, 3))
            if frame % 5 == 0:
                self.game.handle_key(r.choice(keys))
            if frame % 400 == 399: # visit the end screens too
                for enemy in list(self.level.enemy_sprites):
                    enemy.kill()
            elif frame % 300 == 299:
                self.player.health = 0
            self.frames()
            states.add(self.game.state)
            self.assertTrue(0 <= self.player.health <= self.player.max_health)
            self.assertTrue(0 <= self.player.energy <= self.player.max_energy)
        self.assertEqual(states, {'title', 'playing', 'paused', 'help', 'scores', 'options', 'goals'})

class Playtest(unittest.TestCase):
    def test_the_scripted_player_can_play(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
        import playtest
        line = playtest.play(('sword', 2, 'hd', 1, True, 15, 'Normal'))
        self.assertIn('health', line)
        self.assertNotIn(' 0 of 35 killed', line)
        self.assertEqual(line, playtest.play(('sword', 2, 'hd', 1, True, 15, 'Normal'))) # repeatable

if __name__ == '__main__':
    unittest.main()
