from unittest import mock
import helpers
from helpers import *
import gameclock
import sound
import tempfile
import controls
import options
from camera import draw_outline
from level import Level
from minimap import MARKS
from particles import ring_frames
from pickup import HealingLeaf
from main import ENTER_KEYS, MUSIC_KEYS, STEPS, VOLUME_KEYS, WEAPON_KEYS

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

class Prompts(GameTest):
    def lines(self):
        shown = []
        with mock.patch('ui.UI.banner', lambda ui, title, *lines: shown.extend(lines)):
            self.frames()
        return shown

    def test_every_button_that_is_named_does_what_it_says(self):
        with mock.patch('controls.connected', return_value = True):
            for state, wanted in (('title', {'Start': pygame.K_RETURN, 'RB': pygame.K_s, 'Y': pygame.K_d}),
                                  ('paused', {'Start': pygame.K_p, 'X': pygame.K_h, 'B': pygame.K_o, 'Y': pygame.K_t, 'Back': pygame.K_q})):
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
        self.assertEqual(self.player.ready(), {'Dodge': True, 'Fire': True, 'Thunder': True, 'Frost': True, 'Heal': False}) # nothing to heal
        self.player.health = 50
        self.player.dodge()
        self.assertEqual(self.player.ready(), {'Dodge': False, 'Fire': True, 'Thunder': True, 'Frost': True, 'Heal': True})
        self.player.energy = FIREBALL_COST
        self.frames(FPS)
        self.assertEqual(self.player.ready(), {'Dodge': True, 'Fire': True, 'Thunder': True, 'Frost': True, 'Heal': False})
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
                if close == pygame.K_h: # shows the other pages first
                    for page in range(2, HELP_PAGES + 1):
                        self.game.handle_key(close)
                        self.frames()
                        self.assertEqual((self.game.state, self.game.help_page), ('help', page))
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

class Options(GameTest):
    def test_each_can_be_switched_off_and_is_remembered(self):
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_o)
        for key in range(pygame.K_1, pygame.K_1 + len(options.NAMES)):
            self.game.handle_key(key)
        self.frames()
        gameclock.resume()
        self.game = Game()
        self.assertEqual([options.on(name) for name in options.NAMES], [name in options.EXTRAS for name in options.NAMES])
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
            self.assertEqual({name for name in options.NAMES if not options.on(name)}, options.EXTRAS, off)

class Window(GameTest):
    def test_the_mouse_pointer_is_hidden_only_while_playing(self):
        for state, visible in (('playing', False), ('paused', True), ('playing', False), ('title', True)):
            self.game.state = state
            self.frames(2)
            self.assertEqual(bool(pygame.mouse.get_visible()), visible, state)
        self.game.state = 'playing'
        self.player.health = 0
        self.frames()
        self.assertTrue(pygame.mouse.get_visible()) # there are lines to click on

    def test_the_window_has_the_player_as_its_icon(self):
        with mock.patch('pygame.display.set_icon') as icon:
            game = Game()
        icon.assert_called_once_with(game.level.player.image)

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

class BarNumbers(GameTest):
    def test_health_and_energy_are_written_out_and_fit(self):
        self.player.health = 37
        self.player.energy = 12.9
        with mock.patch.object(self.level.ui, 'bar_numbers', wraps = self.level.ui.bar_numbers) as numbers:
            self.frames()
        texts = [call.args[1] for call in numbers.call_args_list]
        self.assertEqual(texts, [f'37/{PLAYER_HEALTH}', f'12/{PLAYER_ENERGY}'])
        self.assertLess(self.level.ui.tiny_font.size('60/60')[0], self.level.ui.energy_rect.width)

class Trails(GameTest):
    def test_lost_health_fades_from_the_bar(self):
        self.open_ground()
        trails = self.level.ui.trails
        self.frames()
        self.assertEqual(trails['health'], 1)
        self.player.health = PLAYER_HEALTH // 2
        self.frames()
        self.assertGreater(trails['health'], 0.95)
        self.frames(FPS * 2)
        self.assertEqual(trails['health'], 0.5)
        self.player.health = PLAYER_HEALTH # healing shows at once
        self.frames()
        self.assertEqual(trails['health'], 1)

class HurtSide(GameTest):
    def test_an_arc_shows_where_a_hit_came_from(self):
        self.open_ground()
        with mock.patch.object(self.level.ui, 'hurt_arc', wraps = self.level.ui.hurt_arc) as arc:
            self.frames(2)
            self.assertFalse(arc.called)
            squid = self.monster('squid', 50, speed = 0)
            while self.player.health == PLAYER_HEALTH:
                self.frames()
            self.put(squid, 20000, 20000)
            self.frames()
            way = arc.call_args.args[1]
            self.assertGreater(way.x, abs(way.y))
            self.frames(FPS * HURT_SIDE_TIME // 1000 + 1)
            arc.reset_mock()
            self.frames()
            self.assertFalse(arc.called)

class DamageNumbers(GameTest):
    def test_they_can_be_switched_off(self):
        self.open_ground()
        squid = self.monster('squid', 50, speed = 0)
        for shown in (True, False):
            squid.health = 1000
            self.level.number_sprites.empty()
            self.level.hit_enemy(squid, 5, object(), (0, 0))
            self.assertEqual(len(self.level.number_sprites), shown)
            options.toggle('numbers')

class Fullscreen(GameTest):
    def test_it_is_remembered(self):
        with mock.patch('pygame.display.toggle_fullscreen') as toggle:
            self.assertFalse(Game().full)
            self.assertFalse(toggle.called)
            self.game.handle_key(pygame.K_F11)
            self.assertTrue(Game().full)
            self.assertEqual(toggle.call_count, 2)
            self.game.handle_key(pygame.K_F11)
            self.assertFalse(Game().full)

    def test_a_display_that_cannot_do_it_stays_in_the_window(self):
        with mock.patch('pygame.display.toggle_fullscreen', side_effect = pygame.error):
            self.game.handle_key(pygame.K_F11)
            self.assertFalse(self.game.full)
            highscore.save_fullscreen(True)
            self.assertFalse(Game().full)

class FadeIn(GameTest):
    def test_a_round_comes_out_of_the_dark(self):
        self.game.level = Level()
        def brightness():
            return sum(pygame.transform.average_color(self.game.screen)[:3])
        self.frames()
        start = brightness()
        self.frames(FADE_FRAMES // 2)
        middle = brightness()
        self.frames(FADE_FRAMES)
        self.assertLess(start, middle)
        self.assertLess(middle, brightness())
        self.assertEqual(self.level.fade_frames, 0)

class VolumeNotice(GameTest):
    def test_a_new_volume_is_shown_for_a_moment(self):
        with mock.patch.object(self.level.ui, 'notice', wraps = self.level.ui.notice) as notice:
            self.frames()
            self.assertFalse(notice.called)
            self.game.handle_key(pygame.K_MINUS)
            self.frames()
            self.assertEqual(notice.call_args.args, ('Volume 90%',))
            self.game.handle_key(pygame.K_m)
            self.frames()
            self.assertEqual(notice.call_args.args, ('Sound off',))
            self.game.handle_key(pygame.K_m)
            self.game.handle_key(pygame.K_EQUALS)
            self.frames(FPS * NOTICE_TIME // 1000 + 2)
            notice.reset_mock()
            self.frames()
            self.assertFalse(notice.called)

class Rumble(GameTest):
    def test_a_hit_shakes_the_controller_unless_switched_off(self):
        self.addCleanup(controls._pads.clear)
        for wanted in (True, False):
            pad = FakePad()
            pad.rumble = mock.Mock()
            controls._pads[7] = pad
            self.player.hurt_time = None
            hurt = lambda *args: setattr(self.player, 'health', self.player.health - 5)
            with mock.patch.object(self.level, 'storm', hurt):
                self.frames()
            self.assertEqual(pad.rumble.called, wanted)
            options.toggle('shake')

    def test_a_controller_without_motors_is_fine(self):
        self.addCleanup(controls._pads.clear)
        controls._pads[7] = FakePad()
        controls.rumble(1, 100)

class CrowdHints(GameTest):
    def test_spells_for_groups_are_suggested_for_groups(self):
        self.open_ground()
        self.player.tried.update(('move', 'attack', 'dodge', 'fire', 'heal'))
        self.monster('squid', 150, speed = 0, attack_radius = 0).alert = True
        self.assertIsNone(self.level.hint())
        self.monster('bamboo', -150, speed = 0, attack_radius = 0).alert = True
        self.assertEqual(self.level.hint(), 'F strikes every monster around you')
        self.player.cast_thunder()
        self.assertEqual(self.level.hint(), 'V slows every monster around you')
        self.player.cast_frost()
        self.assertIsNone(self.level.hint())

class ThirdHelpPage(GameTest):
    def test_every_special_monster_is_explained_and_it_fits(self):
        self.assertEqual(set(VARIANT_TIPS), set(VARIANTS))
        width = lambda text: self.level.ui.small_font.size(text)[0]
        self.assertLess(200 + max(width(tip) for _, tip in VARIANT_TIPS.values()), WIDTH)
        self.assertLess(max(width(tip) for tip in PLACE_TIPS), WIDTH - 40)

class QuitFromTitle(GameTest):
    def test_q_quits_on_the_title_screen_but_not_in_a_fight(self):
        pygame.event.clear()
        self.game.handle_key(pygame.K_q)
        self.assertFalse(pygame.event.peek(pygame.QUIT))
        self.game.go_to_title()
        self.game.handle_key(pygame.K_q)
        self.assertTrue(pygame.event.peek(pygame.QUIT))
        pygame.event.clear()

class TitleLines(GameTest):
    def test_no_line_of_the_title_screen_is_too_wide(self):
        self.game.saved = {'round': 12, 'difficulty': 'Expert', 'score': 1234567}
        self.game.best = 1234567
        self.game.state = 'title'
        for pad in (False, True):
            with mock.patch('controls.connected', return_value = pad), mock.patch.object(self.level.ui, 'banner') as banner:
                self.frames()
            for line in banner.call_args.args[1:]:
                self.assertEqual(self.level.ui.wrap(line), [line])

class SoFar(GameTest):
    def test_the_pause_screen_tells_how_the_round_is_going(self):
        self.level.play_time = 250
        self.player.hits_taken = 1
        self.game.handle_key(pygame.K_p)
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
            self.assertIn('Time 4:10 - 1 hit taken - grade A so far', banner.call_args.args)
            self.player.hits_taken = 7
            self.frames()
            self.assertIn('Time 4:10 - 7 hits taken - grade C so far', banner.call_args.args)

class ControllerLayout(GameTest):
    def test_only_the_left_trigger_casts_frost(self):
        self.assertEqual((controls.layout('win32'), controls.layout('linux')), ((4, 9), (2, 10)))
        self.addCleanup(controls._pads.clear)
        pad = controls._pads[7] = FakePad()
        for trigger, other in ((4, 2), (2, 4)): # as on Windows, and as on Linux
            with mock.patch('controls.LEFT_TRIGGER', trigger):
                for axis, wanted in ((trigger, True), (other, False)):
                    pad.axes = [0] * 6
                    pad.axes[axis] = 1
                    self.assertEqual(bool(controls.Held()[pygame.K_v]), wanted)

class RecordScore(GameTest):
    def test_the_score_turns_gold_beyond_the_best(self):
        def told(best, score):
            highscore._write(best_score = best)
            self.game.level = Level(1, score)
            with mock.patch.object(self.level.ui, 'draw', wraps = self.level.ui.draw) as draw:
                self.frames()
            return draw.call_args.kwargs['record']
        self.assertFalse(told(0, 50)) # the first game has nothing to beat
        self.assertFalse(told(50, 50))
        self.assertTrue(told(50, 51))

class RoundClock(GameTest):
    def test_it_is_shown_unless_switched_off(self):
        self.addCleanup(options.load)
        self.addCleanup(highscore.save_options, [])
        def clock():
            with mock.patch.object(self.level.ui, 'draw', wraps = self.level.ui.draw) as draw:
                self.frames()
            return draw.call_args.kwargs['clock']
        self.level.play_time = 75
        self.assertAlmostEqual(clock(), 75)
        options.toggle('clock')
        self.assertIsNone(clock())

class ArrowColour(GameTest):
    def test_it_has_the_colour_that_the_monster_has_on_the_map(self):
        self.open_ground()
        for number, change in enumerate((lambda e: None, lambda e: setattr(e, 'boss', True), lambda e: setattr(e, 'golden', True), lambda e: e.become_special())):
            target = self.monster('squid', 3000 - number * 100, speed = 0)
            change(target)
            with mock.patch.object(self.level.ui, 'arrow') as arrow:
                self.frames()
            self.assertEqual(arrow.call_args_list[0].args[2], MAP_COLOURS[('monster', 'boss', 'golden', 'special')[number]])

class MoveKeys(GameTest):
    def test_every_move_on_the_list_has_a_key(self):
        for name in self.player.ready():
            self.assertTrue(controls.name_for(name.lower()))

class SecondWeapon(GameTest):
    def test_the_weapon_used_before_is_shown_beside_the_current_one(self):
        box = self.level.ui.weapon_box
        place = (box.right + 6 + 24, box.bottom - 48 + 1)
        self.frames()
        before = self.game.screen.get_at(place)
        self.assertNotEqual(before, pygame.Color('#111111'))
        self.game.handle_key(pygame.K_3)
        self.frames(2)
        self.assertEqual((self.player.weapon_name, self.player.last_weapon), ('axe', 'sword'))
        self.assertEqual(self.game.screen.get_at(place), pygame.Color('#111111'))

class HealingNumbers(GameTest):
    def test_health_gained_is_shown(self):
        self.open_ground()
        self.player.health = 50
        with mock.patch('level.FloatingNumber') as number:
            self.frames()
            number.assert_not_called()
            self.hold(pygame.K_r)
            self.frames()
        self.assertEqual(number.call_args.args[:2], ('+20', '#6fe36f'))

class StrongHits(GameTest):
    def test_their_numbers_are_larger(self):
        self.open_ground()
        enemy = self.monster('raccoon', 300, speed = 0)
        enemy.alert = True
        def height(**kind):
            self.level.number_sprites.empty()
            self.level.hit_enemy(enemy, 10, object(), (0, 0), **kind)
            return self.level.number_sprites.sprites()[0].image.get_height()
        self.assertGreater(height(finisher = True), height())

class Pictures(GameTest):
    def test_f12_saves_what_is_on_the_screen(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch('main.PICTURES', os.path.join(folder, 'new')):
            self.game.handle_key(pygame.K_F12)
            self.frames()
            self.assertEqual(self.game.notice, 'Picture saved in screenshots')
            files = os.listdir(os.path.join(folder, 'new'))
            self.assertEqual(len(files), 1)
            self.assertEqual(pygame.image.load(os.path.join(folder, 'new', files[0])).get_size(), (WIDTH, HEIGTH))
            self.frames()
            self.assertEqual(len(os.listdir(os.path.join(folder, 'new'))), 1)

    def test_a_folder_that_cannot_be_made_does_not_stop_the_game(self):
        with mock.patch('main.os.makedirs', side_effect = OSError):
            self.game.handle_key(pygame.K_F12)
            self.frames()
        self.assertEqual(self.game.notice, 'The picture could not be saved')

class SavedRound(GameTest):
    def test_the_title_screen_tells_what_would_be_continued(self):
        self.game.saved = {'round': 5, 'difficulty': 'Hard', 'score': 8200}
        self.assertEqual(self.game.start_lines()[0], 'Press C to continue round 5 (hard, score 8200)')

class MusicVolume(GameTest):
    def test_it_changes_the_music_alone_and_is_remembered(self):
        self.addCleanup(sound.apply, 1, False, 1)
        music, other = pygame.mixer.music.get_volume, self.player.attack_sound.get_volume
        full, before = music(), other()
        for _ in range(5):
            self.game.handle_key(pygame.K_COMMA)
        self.assertEqual(self.game.notice, 'Music 50%')
        self.assertAlmostEqual(music(), full / 2, delta = 0.02)
        self.assertEqual(other(), before)
        self.game = Game()
        self.assertAlmostEqual(music(), full / 2, delta = 0.02)
        for _ in range(9):
            self.game.handle_key(pygame.K_PERIOD)
        self.assertAlmostEqual(music(), full, delta = 0.01)
        for bad in ('loud', -1, 7, None, True):
            highscore._write(music_volume = bad)
            self.assertEqual(highscore.load_music_volume(), 1)

class BossHelp(GameTest):
    def test_every_boss_is_explained_and_it_fits(self):
        self.assertEqual(set(BOSS_TIPS), set(BOSSES))
        width = lambda text: self.level.ui.small_font.size(text)[0]
        self.assertLess(200 + max(width(tip) for tip in BOSS_TIPS.values()), WIDTH)
        self.assertLess(max(width(tip) for tip in LATER_TIPS), WIDTH - 40)

class OnlyTheScreen(GameTest):
    def test_leaving_out_what_is_far_away_changes_nothing(self):
        level = self.game.level = Level(3)
        group, screen = level.visible_sprites, self.game.screen
        for enemy in level.enemy_sprites.sprites()[::4]:
            self.put(self.player, *enemy.pos)
            group.custom_draw(self.player)
            picture = pygame.image.tobytes(screen, 'RGB')
            screen.blit(group.floor_surface, -group.offset)
            for sprite in sorted(group.sprites(), key = lambda sprite: (not getattr(sprite, 'flat', False), sprite.rect.centery)):
                if hasattr(sprite, 'shadow'):
                    screen.blit(sprite.shadow, sprite.shadow_place().topleft - group.offset)
                screen.blit(sprite.image, sprite.rect.topleft - group.offset)
            self.assertTrue(pygame.image.tobytes(screen, 'RGB') == picture) # every pixel

class LongBanner(GameTest):
    def test_the_heading_and_the_last_line_both_stay_on_the_screen(self):
        def white(area):
            return pygame.mask.from_threshold(self.game.screen.subsurface(area), 'white', (60, 60, 60)).count()
        def shown(*lines):
            self.game.screen.fill('black')
            self.level.ui.banner('VICTORY', *lines)
            self.assertEqual(white((0, 0, WIDTH, 8)) + white((0, HEIGTH - 8, WIDTH, 8)), 0)
            return white((0, 0, WIDTH, HEIGTH))
        heading = shown()
        line = shown('upgrade') - heading
        for lines in (12, 16, 20, 24):
            self.assertEqual(shown(*['upgrade'] * lines), heading + lines * line) # nothing is cut off or covered

class LastUsed(GameTest):
    def test_texts_name_the_keys_of_what_was_used_last(self):
        self.addCleanup(controls._pads.clear)
        controls._pads[7] = FakePad()
        def after(kind, **details):
            self.game.handle_event(pygame.event.Event(kind, **details))
            self.assertEqual(controls.prompt('keys', 'buttons'), {'E': 'keys', 'X': 'buttons'}[controls.name_for('fire')])
            return controls.prompt('keys', 'buttons')
        for kind, details, wanted in ((pygame.JOYBUTTONDOWN, {'button': controls.B}, 'buttons'),
                                      (pygame.KEYDOWN, {'key': pygame.K_F1}, 'keys'),
                                      (pygame.JOYAXISMOTION, {'axis': 0, 'value': 0.1}, 'keys'), # the stick only trembles
                                      (pygame.JOYAXISMOTION, {'axis': controls.LEFT_TRIGGER, 'value': -1}, 'keys'), # a trigger at rest
                                      (pygame.JOYAXISMOTION, {'axis': 0, 'value': -0.9}, 'buttons'),
                                      (pygame.MOUSEBUTTONDOWN, {'button': 1, 'pos': (0, 0)}, 'keys'),
                                      (pygame.JOYHATMOTION, {'value': (0, 1)}, 'buttons')):
            self.assertEqual(after(kind, **details), wanted, (kind, details))
        controls._pads.clear()
        self.assertEqual(controls.prompt('keys', 'buttons'), 'keys')

class MenuCursor(GameTest):
    def steer(self, *keys):
        for key in keys:
            self.game.handle_key(key)

    def chosen(self):
        self.frames()
        return self.level.ui.chosen

    def test_enter_does_what_the_chosen_line_says(self):
        self.steer(pygame.K_p)
        self.assertEqual(self.chosen(), 'Press P to continue')
        self.steer(pygame.K_DOWN, pygame.K_DOWN)
        self.assertEqual(self.chosen(), 'Press O for options')
        self.steer(pygame.K_RETURN, pygame.K_o)
        self.assertEqual((self.game.state, self.chosen()), ('paused', 'Press O for options')) # it stays there
        self.steer(pygame.K_UP, pygame.K_UP, pygame.K_UP, pygame.K_UP, pygame.K_KP_ENTER) # around, from the first to the last
        self.assertEqual(self.game.state, 'title')
        self.assertEqual(self.chosen(), 'Press Enter to start')
        self.steer(pygame.K_RETURN)
        self.assertEqual((self.game.state, self.chosen()), ('playing', None))

    def test_the_title_screen_names_no_key_that_would_do_something_else(self):
        self.game.saved = {'round': 5, 'difficulty': 'Hard', 'score': 8200, **self.player.gear()}
        self.game.state = 'title'
        self.assertEqual(self.chosen(), 'Press Enter for a new game')
        self.steer(pygame.K_UP)
        self.assertIn('continue round 5', self.chosen())
        self.assertFalse(any('Enter' in line for line, _ in self.game.choices()))
        self.steer(pygame.K_RETURN)
        self.assertEqual((self.game.state, self.level.round_number), ('playing', 5))

    def test_leaving_a_round_starts_at_the_harmless_line(self):
        self.level.kills = {'squid': 1}
        for steps, state in ((0, 'playing'), (1, 'title')):
            self.steer(pygame.K_p, pygame.K_t, pygame.K_LEFT)
            self.assertEqual(self.chosen(), 'Press P to continue playing')
            self.steer(*[pygame.K_UP] * steps, pygame.K_RETURN)
            self.assertEqual(self.game.state, state)

    def test_only_the_chosen_line_is_marked(self):
        gold = lambda: pygame.mask.from_threshold(self.game.screen, '#ffd75e', (2, 2, 2)).count()
        self.game.screen.fill('black')
        self.level.ui.banner('PAUSED', 'one', 'two')
        self.assertEqual(gold(), 0)
        self.level.ui.chosen = 'two'
        self.level.ui.banner('PAUSED', 'one', 'two')
        self.assertGreater(gold(), 100)

class MenuStick(GameTest):
    def setUp(self):
        super().setUp()
        self.addCleanup(controls._pads.clear)
        self.addCleanup(controls._tilt.clear)
        controls._pads[7] = FakePad()

    def send(self, kind, **details):
        self.game.handle_event(pygame.event.Event(kind, **details))

    def test_the_stick_and_the_d_pad_move_one_line_per_push(self):
        self.game.pause()
        for value in (0.5, 0.8, 1, 0.5, 0, 1): # two pushes
            self.send(pygame.JOYAXISMOTION, axis = 1, value = value)
        self.send(pygame.JOYHATMOTION, value = (0, 1))
        self.send(pygame.JOYHATMOTION, value = (0, 0))
        self.assertEqual(self.game.chosen(), ('Press X for help', pygame.K_h))
        self.send(pygame.JOYBUTTONDOWN, button = controls.A)
        self.assertEqual(self.game.state, 'help')
        self.send(pygame.JOYAXISMOTION, axis = 0, value = 1)
        self.assertEqual(self.game.help_page, 2)
        self.send(pygame.JOYBUTTONDOWN, button = controls.B)
        self.assertEqual(self.game.state, 'paused')

    def test_every_line_of_the_title_screen_can_be_reached(self):
        self.game.state = 'title'
        for _, key in self.game.choices():
            self.assertEqual(self.game.chosen()[1], key)
            self.send(pygame.JOYHATMOTION, value = (0, -1))

    def test_b_takes_back_the_wish_to_leave(self):
        self.level.kills = {'squid': 1}
        self.game.pause()
        self.send(pygame.JOYBUTTONDOWN, button = controls.Y)
        self.assertEqual(self.game.screen_name(), 'leaving')
        self.send(pygame.JOYBUTTONDOWN, button = controls.B)
        self.assertEqual(self.game.screen_name(), 'paused')

class HelpPages(GameTest):
    def test_left_and_right_turn_the_pages(self):
        self.game.state = 'title'
        self.game.handle_key(pygame.K_h)
        for key, page in ((pygame.K_LEFT, 1), (pygame.K_RIGHT, 2), (pygame.K_RIGHT, 3), (pygame.K_LEFT, 2), *[(pygame.K_RIGHT, page) for page in (3, 4, 5, 5)]):
            self.game.handle_key(key)
            self.assertEqual((self.game.state, self.game.help_page), ('help', page))
        for pad in (False, True):
            with mock.patch('controls.connected', return_value = pad):
                for end in ('for the next page', 'to go back'):
                    self.assertEqual(len(self.level.ui.wrap(self.level.ui.page_line(end))), 1)

class RestlessStick(GameTest):
    def test_a_stick_that_trembles_does_not_answer_a_question(self):
        self.level.kills = {'squid': 1}
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_t)
        for value in (0.02, -0.03, 0):
            self.game.handle_event(pygame.event.Event(pygame.JOYAXISMOTION, axis = 0, value = value, instance_id = 7))
        self.assertEqual(self.game.leaving, pygame.K_t)


class OptionsWithACursor(GameTest):
    def setUp(self):
        super().setUp()
        self.addCleanup(sound.apply, 1, False, 1)
        self.addCleanup(controls._pads.clear)
        controls._pads[7] = FakePad()
        self.game.pause()
        self.press(controls.B)

    def press(self, *buttons):
        for button in buttons:
            self.game.handle_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button = button))

    def push(self, x, y):
        self.game.handle_event(pygame.event.Event(pygame.JOYHATMOTION, value = (x, y)))

    def test_a_controller_reaches_every_option_and_goes_back(self):
        for name in options.NAMES:
            before = options.on(name)
            self.press(controls.A)
            self.assertNotEqual(options.on(name), before, name)
            self.push(0, -1)
        self.press(controls.A)
        self.assertTrue(sound.muted())
        self.push(0, -1)
        self.press(controls.A)
        self.assertEqual(self.game.state, 'keys')
        self.press(controls.A, controls.B, controls.B) # wait for a key, do not, and back
        self.assertEqual(self.game.state, 'options')
        self.push(0, -1)
        self.press(controls.A)
        self.assertEqual(self.game.state, 'paused')
        self.press(controls.B, controls.B)
        self.assertEqual(self.game.state, 'paused')

    def test_left_and_right_change_the_volume_or_switch(self):
        self.push(1, 0)
        self.assertFalse(options.on('shake'))
        self.push(-1, 0)
        self.assertTrue(options.on('shake'))
        while self.game.chosen()[1] != pygame.K_4:
            self.push(0, -1)
        self.push(-1, 0)
        self.assertEqual((self.game.chosen()[0], sound.level()), ('Music on, 90%', 1))
        while self.game.chosen()[1] != pygame.K_m:
            self.push(0, -1)
        self.push(-1, 0)
        self.push(-1, 0)
        self.assertEqual(self.game.chosen()[0], 'Volume 80%')
        self.push(1, 0)
        self.assertEqual(self.game.chosen()[0], 'Volume 90%')

    def test_no_text_promises_a_key_that_a_controller_does_not_have(self):
        for muted in (False, True):
            sound.apply(muted = muted)
            for state in ('options', 'paused', 'title'):
                self.game.state = state
                with mock.patch.object(self.level.ui, 'banner') as banner:
                    self.frames()
                text = '\n'.join(banner.call_args.args)
                self.assertNotRegex(text, r'\b[1-9M]: |with - and|\bM turns|Enter|Press [CDGHOPQRST] ')

class UpgradesWithACursor(GameTest):
    def win(self, score = 0):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.level.score = score
        self.frames(UPGRADE_DELAY + 1)

    def test_arrows_and_enter_choose_an_upgrade(self):
        self.win()
        wanted = self.level.offers[2]
        for key in (pygame.K_DOWN, pygame.K_DOWN):
            self.game.handle_key(key)
        self.frames()
        self.assertTrue(any(line.startswith(self.level.ui.chosen) and UPGRADES[wanted][0] in line for line, _ in self.level.ui.places))
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual((self.level.round_number, self.player.taken(wanted)), (2, 1))
        self.assertEqual(self.game.cursors, {}) # the next choice begins at the top

    def test_the_line_for_others_can_be_chosen_only_while_it_is_there(self):
        self.win(score = 5000)
        before = list(self.level.offers)
        self.game.handle_key(pygame.K_UP)
        self.game.handle_key(pygame.K_RETURN)
        self.assertFalse(set(before) & set(self.level.offers))
        self.assertEqual(self.game.chosen()[1], pygame.K_1)
        self.assertEqual(len(self.game.choices()), UPGRADES_OFFERED)

    def test_enter_does_nothing_before_the_choice_appears(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(5)
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual(self.level.round_number, 1)

    def test_a_takes_the_marked_one(self):
        self.addCleanup(controls._pads.clear)
        controls._pads[7] = FakePad()
        for pushes, place in ((0, 1), (1, 2), (3, 0)): # it starts at the second, and there is a fourth line
            self.game.level = Level()
            self.win()
            wanted = self.level.offers[place]
            for _ in range(pushes):
                self.game.handle_event(pygame.event.Event(pygame.JOYHATMOTION, value = (0, -1)))
            self.frames()
            self.assertEqual(self.level.ui.chosen, f'{place + 1}: ')
            self.game.handle_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button = controls.A))
            self.assertEqual((self.level.round_number, self.player.taken(wanted)), (2, 1), pushes)

class MouseInMenus(GameTest):
    def point(self, start, click = True, move = True):
        self.frames()
        place = next(area.center for line, area in self.level.ui.places if line.startswith(start))
        if move:
            self.game.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos = place))
        if click:
            self.game.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos = place, button = 1))

    def test_a_click_does_what_the_line_says(self):
        self.game.pause()
        self.point('Press H', click = False)
        self.assertEqual((self.game.state, self.game.chosen()[1]), ('paused', pygame.K_h))
        self.point('Press H')
        for _ in range(HELP_PAGES):
            self.assertEqual(self.game.state, 'help')
            self.game.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos = (5, 5), button = 1))
        self.point('Press O')
        self.point('3: Hints', move = False)
        self.assertFalse(options.on('hints'))
        self.point('Press O')
        self.point('Time') # no choice
        self.assertEqual(self.game.state, 'paused')
        self.point('Press P')
        self.assertEqual(self.game.state, 'playing')

    def test_a_late_swing_does_not_choose_an_upgrade(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.point('2: ', move = False)
        self.assertEqual(self.level.round_number, 1)
        wanted = self.level.offers[1]
        self.point('2: ')
        self.assertEqual((self.level.round_number, self.player.taken(wanted)), (2, 1))

    def test_after_dying_the_arrows_change_nothing(self):
        self.player.health = 0
        self.frames()
        self.game.handle_key(pygame.K_DOWN)
        self.assertEqual(self.game.chosen()[1], pygame.K_RETURN)
        self.point('Press T')
        self.assertEqual(self.game.state, 'title')

class MapShapes(GameTest):
    def test_each_kind_can_be_told_apart_without_its_colour(self):
        self.open_ground()
        MiniMap.change() # the large one
        enemy = self.monster('squid', 0, speed = 0)
        self.put(enemy, self.player.pos.x + 500, self.player.pos.y)
        def shape():
            self.game.screen.fill('black')
            self.level.map.draw(self.game.screen, self.level)
            x, y = self.level.map.spot(enemy.hitbox.center)
            around = self.game.screen.subsurface((x - 10, y - 10, 20, 20))
            kind = 'boss' if enemy.boss else 'golden' if enemy.golden else 'special' if enemy.variant else 'monster'
            mask = pygame.mask.from_threshold(around, MAP_COLOURS[kind], (2, 2, 2))
            return tuple(mask.get_at((i, j)) for i in range(20) for j in range(20))
        seen = {shape()}
        enemy.variant = 'fiery'
        seen.add(shape())
        enemy.golden = True
        seen.add(shape())
        enemy.boss = True
        seen.add(shape())
        self.assertEqual(len(seen), 4)
        self.assertNotIn(tuple([0] * 400), seen)

class Outlines(GameTest):
    def test_monsters_get_a_white_line_only_when_wanted(self):
        self.addCleanup(options.load)
        self.addCleanup(highscore.save_options, [])
        self.open_ground()
        self.frames()
        self.monster('bamboo', 150, speed = 0)
        level, screen = self.level, self.game.screen
        def picture():
            level.visible_sprites.custom_draw(self.player)
            return screen.copy()
        plain = picture()
        options.toggle('outlines')
        outlined = picture()
        changed = pygame.mask.from_threshold(outlined, (0, 0, 0), (1, 1, 1), plain)
        changed.invert()
        self.assertGreater(changed.count(), 200)
        self.assertEqual(len(changed.get_bounding_rects()), 1) # around the monster, and not the player
        self.assertEqual(options.on('outlines'), True)
        options.load()
        self.assertTrue(options.on('outlines')) # remembered

class ChosenKeys(GameTest):
    def setUp(self):
        super().setUp()
        self.addCleanup(controls._changed.clear)
        self.open_ground()

    def choose(self, *keys):
        self.game.pause()
        for key in (pygame.K_o, pygame.K_k, *keys, pygame.K_ESCAPE, pygame.K_o):
            self.frames() # every page can be drawn
            self.game.handle_key(key)
        self.assertEqual(self.game.state, 'paused')
        self.game.resume()

    def test_a_move_gets_another_key_which_is_shown_and_remembered(self):
        self.choose(pygame.K_e, pygame.K_j)
        self.hold(pygame.K_e)
        self.frames(2)
        self.assertEqual(self.player.spells_cast, 0)
        self.hold(pygame.K_j)
        self.frames(2)
        self.assertEqual((self.player.spells_cast, controls.name_for('fire')), (1, 'J'))
        with mock.patch('controls.connected', return_value = True):
            self.assertEqual(controls.name_for('fire'), 'X')
        self.game = Game()
        self.assertEqual(controls.key_of('fire'), pygame.K_j)
        with mock.patch.object(self.level.ui, 'banner') as banner:
            self.frames()
        self.assertIn('Shift dodges - J fireball - F thunder - V frost - R heals', banner.call_args.args)

    def test_two_moves_swap_when_one_takes_the_key_of_the_other(self):
        self.choose(pygame.K_LSHIFT, pygame.K_SPACE)
        self.assertEqual((controls.key_of('dodge'), controls.key_of('attack')), (pygame.K_SPACE, pygame.K_LSHIFT))
        self.hold(pygame.K_SPACE)
        self.frames()
        self.assertTrue(self.player.dodging())
        self.assertFalse(self.player.attacking)
        self.choose(pygame.K_BACKSPACE)
        self.assertEqual((controls.key_of('dodge'), controls.name_for('dodge')), (pygame.K_LSHIFT, 'Shift'))

    def test_keys_with_another_task_are_refused(self):
        self.choose(pygame.K_f, pygame.K_w, pygame.K_1, pygame.K_UP, None, pygame.K_ESCAPE)
        self.assertEqual(controls._changed, {})
        self.assertLessEqual({*WEAPON_KEYS, *VOLUME_KEYS, *MUSIC_KEYS, *STEPS, *ENTER_KEYS}, controls.FIXED)

    def test_with_a_cursor_too(self):
        self.choose(pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN, pygame.K_RCTRL)
        self.assertEqual(controls.key_of('fire'), pygame.K_RCTRL)

    def test_broken_choices_are_ignored(self):
        for keys in (None, [1], {'fire': 'j'}, {'fire': pygame.K_w}, {'fire': pygame.K_f}, {'fly': pygame.K_j}, {'fire': -4}, {'fire': 10 ** 12}):
            highscore._write(keys = keys)
            controls.load_keys()
            self.assertEqual(controls._changed, {}, keys)

class Pitches(GameTest):
    def test_a_repeated_sound_is_never_the_same_twice_in_a_row(self):
        self.addCleanup(sound.apply, 1, False, 1)
        swing = self.player.attack_sound
        copies = sound._pitches[swing]
        self.assertEqual(len(copies), 1 + len(SOUND_PITCHES))
        for copy, pitch in zip(copies[1:], SOUND_PITCHES):
            self.assertAlmostEqual(copy.get_length(), swing.get_length() / pitch, 2)
        before = None
        heard = set()
        for _ in range(60):
            sound.play(swing)
            self.assertIsNot(sound._last[swing], before)
            before = sound._last[swing]
            heard.add(before)
        self.assertEqual(heard, set(copies))
        for level, muted in ((0.5, False), (0.5, True)): # all of them follow the volume
            sound.apply(level, muted)
            self.assertEqual(len({copy.get_volume() for copy in copies}), 1)
        self.assertEqual(copies[1].get_volume(), 0)

    def test_a_swing_uses_it_and_does_not_change_the_luck_of_the_game(self):
        self.open_ground()
        state = random.getstate()
        with mock.patch('sound._dice.choice', side_effect = lambda choices: choices[0]) as choice:
            self.player.start_attack()
        self.assertTrue(choice.called)
        self.assertEqual(random.getstate(), state)

class Blows(GameTest):
    def test_a_finishing_blow_shakes_the_picture_and_sends_out_a_ring(self):
        self.addCleanup(options.load)
        self.addCleanup(highscore.save_options, [])
        self.open_ground()
        self.monster('raccoon', 60, speed = 0, attack_radius = 0, health = 9999, knockback = 0).health = 9999
        def rings():
            return [sprite for sprite in self.level.visible_sprites if getattr(sprite, 'frames', None) is ring_frames()]
        def swing(finisher):
            self.player.facing = 'right'
            self.player.start_attack()
            self.player.finisher = finisher
            shaken, seen = 0, 0
            while self.player.attacking:
                self.frames()
                shaken, seen = max(shaken, self.level.visible_sprites.shake), max(seen, len(rings()))
            self.frames(FPS)
            self.assertEqual((self.level.visible_sprites.shake, rings()), (0, [])) # it is over soon
            return shaken, seen
        self.assertEqual(swing(False), (0, 0))
        self.assertEqual(swing(True), (BLOW_SHAKE, 1))
        options.toggle('shake')
        self.assertEqual(swing(True), (0, 1))
        options.toggle('flashing')
        self.assertEqual(swing(True), (0, 0))


class UnwantedSwitching(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()
        self.pad = FakePad()
        pads = mock.patch.dict(controls._pads, {7: self.pad})
        pads.start()
        self.addCleanup(pads.stop)

    def send(self, kind, **details):
        self.game.handle_event(pygame.event.Event(kind, **details))

    def test_starting_again_with_rb_keeps_the_weapon(self):
        self.send(pygame.JOYBUTTONDOWN, button = controls.START)
        self.pad.buttons = {controls.RB}
        self.send(pygame.JOYBUTTONDOWN, button = controls.RB)
        self.assertEqual(self.game.state, 'playing')
        self.frames(5)
        self.assertEqual(self.player.weapon_name, 'sword')
        self.pad.buttons = set()
        self.frames()
        self.pad.buttons = {controls.RB}
        self.frames(2)
        self.assertEqual(self.player.weapon_name, 'lance')

    def test_a_wheel_moved_sideways_keeps_the_weapon(self):
        self.send(pygame.MOUSEWHEEL, x = 1, y = 0)
        self.frames(2)
        self.assertEqual(self.player.weapon_name, 'sword')
        self.send(pygame.MOUSEWHEEL, x = 0, y = -1)
        self.frames(2)
        self.assertEqual(self.player.weapon_name, 'lance')

class QuickPictures(GameTest):
    def test_pictures_taken_within_a_second_are_all_kept(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch('main.PICTURES', folder), mock.patch('main.time.strftime', return_value = 'now'):
            for _ in range(3):
                self.game.handle_key(pygame.K_F12)
                self.frames()
            self.assertEqual(sorted(os.listdir(folder)), ['now (2).png', 'now (3).png', 'now.png'])

class ReadableNews(GameTest):
    def dark(self, place, strength):
        screen = self.game.screen
        screen.fill('white')
        self.level.ui.announce('Round 6', ['A giant spirit is waiting'], strength)
        return screen.get_at(place)[0] < 200

    def test_news_stand_on_a_dark_band_that_fades_with_them(self):
        beside = WIDTH // 2, 178 # between the two lines
        self.assertTrue(self.dark(beside, 1))
        self.assertFalse(self.dark(beside, 0))
        self.assertFalse(self.dark((20, 178), 1)) # only behind the words

    def test_news_without_a_title_have_a_band_only_behind_their_line(self):
        self.game.screen.fill('white')
        self.level.ui.announce('', ['The last monsters are coming for you'], 1)
        self.assertEqual(self.game.screen.get_at((WIDTH // 2, 130))[0], 255)
        self.assertLess(self.game.screen.get_at((WIDTH // 2, 218))[0], 200)

class ThingsHelp(GameTest):
    def test_the_fifth_page_shows_things_and_fits(self):
        width = lambda text: self.level.ui.small_font.size(text)[0]
        self.assertLess(200 + max(width(tip) for _, tip in THING_TIPS.values()), WIDTH)
        self.assertLess(max(width(tip) for tip in FIGHT_TIPS), WIDTH - 40)
        self.game.state, self.game.help_page = 'help', 5
        with mock.patch.object(self.level.ui, 'display_surface', wraps = self.game.screen) as screen, mock.patch.object(self.level.ui, 'bounty_mark') as mark:
            screen.get_size.return_value = (WIDTH, HEIGTH)
            self.level.ui.help(5)
        self.assertTrue(mark.called)
        self.assertLess(max(call.args[1].bottom for call in screen.blit.call_args_list if isinstance(call.args[1], pygame.Rect)), HEIGTH)

class ButtonsFromMenus(GameTest):
    def setUp(self):
        super().setUp()
        self.open_ground()
        self.pad = FakePad()
        pads = mock.patch.dict(controls._pads, {7: self.pad})
        pads.start()
        self.addCleanup(pads.stop)

    def press_a(self):
        self.pad.buttons = {controls.A}
        self.game.handle_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button = controls.A))

    def check_no_swing(self):
        self.assertEqual(self.game.state, 'playing')
        self.frames(20)
        self.assertFalse(self.player.attacking) # A is still down
        self.pad.buttons = set()
        self.frames()
        self.pad.buttons = {controls.A}
        self.frames()
        self.assertTrue(self.player.attacking)

    def test_continuing_after_a_pause(self):
        self.game.pause()
        self.press_a()
        self.check_no_swing()

    def test_starting_a_game(self):
        self.game.go_to_title()
        self.press_a()
        self.check_no_swing()

    def test_choosing_an_upgrade(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.press_a()
        self.assertEqual(self.level.round_number, 2)
        self.check_no_swing()

    def test_a_click_on_a_line(self):
        self.game.pause()
        self.frames()
        place = next(area.center for line, area in self.level.ui.places if line.endswith('to continue'))
        with mock.patch('pygame.mouse.get_pressed', return_value = (True, False, False)):
            self.game.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos = place, button = 1))
            self.assertEqual(self.game.state, 'playing')
            self.frames(5)
            self.assertFalse(self.player.attacking)

class RunColumns(GameTest):
    def test_the_rows_of_the_best_runs_line_up(self):
        runs = [[1234567, 12, 'Hard'], [9800, 3, 'Normal'], [70, 1, 'Easy']]
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.level.ui.scores(runs, {}, {}, highscore.load_stats(), {}, {})
        rows = banner.call_args.args[1:4]
        for row, (score, number, difficulty) in zip(rows, runs):
            self.assertEqual(row.split(), [row[:2], str(score), '-', 'round', str(number), '-', difficulty])
        for column in ('-', 'round'):
            self.assertEqual(len({row.index(column) for row in rows}), 1, column)
        # and the same letters stand at the same places on the screen, whatever the letters are
        places = [area for line, area in self.level.ui.places if line in rows]
        self.assertEqual(len(places), 3)
        self.assertLessEqual(max(area.left for area in places) - min(area.left for area in places), 2)

class LargeText(GameTest):
    def setUp(self):
        super().setUp()
        self.addCleanup(options.load)
        self.addCleanup(highscore.save_options, [])

    def drawn(self, draw):
        """All that this puts on the screen, as one area."""
        with mock.patch.object(self.level.ui, 'display_surface', wraps = self.game.screen) as screen:
            draw()
        places = [call.args[1] for call in screen.blit.call_args_list]
        return places[0].unionall(places[1:])

    def test_hints_news_and_messages_grow(self):
        ui = self.level.ui
        for draw in (lambda: ui.hint('Space attacks'), lambda: ui.announce('', ['A giant squid is waiting'], 1), lambda: ui.notice('Volume 90%')):
            before = self.drawn(draw)
            self.game.state = 'options'
            self.game.handle_key(pygame.K_8)
            after = self.drawn(draw)
            self.game.handle_key(pygame.K_8)
            self.assertGreater(after.width, before.width * 1.2)
            self.assertGreater(after.height, before.height)

    def test_the_longest_ones_still_fit(self):
        options.toggle('large_text')
        for number in (2, 6, 8, 10, 14, 15, 20, 35):
            self.game.level = Level(number)
            self.level.series = 3
            area = self.drawn(lambda: self.level.ui.announce(f'ROUND {number}', self.level.news(), 1))
            self.assertTrue(self.game.screen.get_rect().contains(area), number)
            self.assertLess(area.bottom, HEIGTH - 200, number)
        area = self.drawn(lambda: self.level.ui.hint('The shrine does nothing while monsters are after you'))
        self.assertEqual(len(self.level.ui.wrap('The shrine does nothing while monsters are after you', width = HINT_WIDTH - 34)), 1) # one line as long as letters are small
        self.assertGreater(area.left, self.level.ui.weapon_box.right)
        self.assertLessEqual(area.right, self.level.map.spot((0, 0)).x)

    def test_a_hint_stands_above_the_bar_of_a_boss(self):
        self.game.level = Level(3)
        self.open_ground()
        boss = self.level.boss
        boss.alert = True
        self.put(self.player, *(self.level.shrine.rect.center + pygame.math.Vector2(0, 80)))
        for large in (False, True):
            hint = self.drawn(lambda: self.level.ui.hint(self.level.shrine_hint(), self.level.boss_fights()))
            with mock.patch('pygame.draw.rect'), mock.patch('pygame.draw.line'):
                bar = self.drawn(lambda: self.level.ui.boss_bar(boss)) # its name; the bar is below that
            self.assertLessEqual(hint.bottom, bar.top, large)
            options.toggle('large_text')
        with mock.patch.object(self.level.ui, 'hint') as told:
            self.level.fade_frames = 0
            self.frames()
        self.assertTrue(told.call_args.args[1])

class Recharging(GameTest):
    def colours(self, name):
        """How many pixels of this name are white, grey and gold, as it is drawn now."""
        ui = self.level.ui
        picture = ui.move_name(name, self.player.ready()[name], self.player.recharged()[name]).convert()
        return [pygame.mask.from_threshold(picture, colour, (2, 2, 2)).count() for colour in ('white', '#777777', '#ffd75e')]

    def test_the_name_of_a_spell_fills_up_with_energy(self):
        self.assertEqual(self.colours('Fire')[1:], [0, 0])
        whites = []
        for energy in (0, 8, 13, 17):
            self.player.energy = energy
            white, grey, gold = self.colours('Fire')
            self.assertEqual(gold, 0)
            self.assertGreater(grey, 0, energy)
            whites.append(white)
        self.assertEqual(whites[0], 0)
        self.assertEqual(whites, sorted(set(whites)))

    def test_a_dodge_is_gold_for_a_moment_once_it_works_again(self):
        self.open_ground()
        self.frames(2)
        self.player.dodge()
        self.frames(int(DODGE_COOLDOWN * FPS / 1000 / 2))
        self.assertTrue(0.4 < self.player.recharged()['Dodge'] < 0.6)
        while not self.player.can_dodge():
            self.assertLess(self.player.recharged()['Dodge'], 1)
            self.frames()
        self.assertGreater(self.colours('Dodge')[2], 0)
        self.frames(READY_FRAMES + 1)
        white, grey, gold = self.colours('Dodge')
        self.assertGreater(white, 0)
        self.assertEqual((grey, gold), (0, 0))

    def test_a_shorter_wait_and_full_health_count(self):
        self.frames(60)
        self.player.dodge_rate = 2
        self.player.dodge()
        self.frames(int(DODGE_COOLDOWN * FPS / 1000 / 2) + 1)
        self.assertEqual(self.player.recharged()['Dodge'], 1)
        self.assertEqual(self.player.recharged()['Heal'], 0)
        self.player.health -= 30
        self.assertEqual(self.player.recharged()['Heal'], 1)

class LargeMap(GameTest):
    def setUp(self):
        super().setUp()
        self.game.level = Level(2)
        self.level.fade_frames = self.level.announce_frames = 0

    def words(self):
        """What stands beside the map."""
        font = mock.Mock(wraps = self.level.ui.small_font)
        self.level.map.explain(self.game.screen, font)
        return [call.args[0] for call in font.render.call_args_list]

    def test_barrels_are_on_the_large_map_only(self):
        for large in (False, True):
            self.frames()
            for barrel in self.level.barrel_sprites:
                place = [round(value) for value in self.level.map.spot(barrel.rect.center)]
                self.assertEqual(self.game.screen.get_at(place) == pygame.Color(BARREL_COLOUR), large)
            MiniMap.change()

    def test_the_marks_are_explained_as_long_as_they_are_there(self):
        MiniMap.change()
        self.frames()
        self.assertEqual(self.words(), ['You', 'Monster', 'Golden monster', 'Bounty', 'Healing pool', 'Shrine', 'Barrel'])
        for barrel in self.level.barrel_sprites.sprites():
            barrel.kill()
        self.level.shrine.used = True
        HealingLeaf((500, 500), [self.level.visible_sprites, self.level.pickup_sprites])
        self.frames()
        self.assertEqual(self.words(), ['You', 'Monster', 'Golden monster', 'Bounty', 'Healing leaf', 'Healing pool'])

    def test_all_of_them_fit_beside_the_map(self):
        MiniMap.change()
        self.frames()
        self.level.map.seen = set(MARKS)
        area = self.level.map.explain(self.game.screen, self.level.ui.small_font)
        self.assertEqual(len(self.words()), len(MARKS))
        self.assertTrue(self.game.screen.get_rect().contains(area))
        self.assertGreater(area.top, 10 + 9 * 28) # below the score and all that can stand under it

class SlowerGame(GameTest):
    def setUp(self):
        super().setUp()
        self.addCleanup(gameclock.reset)
        self.addCleanup(options.load)
        self.addCleanup(highscore.save_options, [])

    def at(self, ticks):
        return mock.patch('gameclock.pygame.time.get_ticks', return_value = ticks)

    def test_game_time_runs_slower_without_a_jump(self):
        gameclock.reset()
        with self.at(1000):
            self.assertEqual(gameclock.now(), 1000)
            gameclock.set_speed(0.75)
            self.assertEqual(gameclock.now(), 1000)
        with self.at(1400):
            self.assertEqual(gameclock.now(), 1300)
            gameclock.pause()
        with self.at(9000):
            gameclock.set_speed(1) # changed on the pause screen
            self.assertEqual(gameclock.now(), 1300)
            gameclock.resume()
        with self.at(9100):
            self.assertEqual(gameclock.now(), 1400)

    def test_the_option_slows_frames_and_time_alike(self):
        self.assertEqual(self.game.speed(), 1)
        self.game.state = 'options'
        self.game.handle_key(pygame.K_9)
        self.assertEqual(self.game.speed(), SLOWER)
        options.load()
        self.assertEqual(self.game.speed(), SLOWER) # remembered
        self.game.state = 'playing'
        self.frames()
        before = gameclock.now()
        self.frames(60)
        self.assertAlmostEqual(gameclock.now() - before, 60 * 1000 / FPS * SLOWER, delta = 2)
        self.game.clock = mock.Mock()
        self.game.clock.tick.side_effect = KeyboardInterrupt # to leave the endless loop
        with self.assertRaises(KeyboardInterrupt):
            self.game.run()
        self.assertEqual(self.game.clock.tick.call_args.args, (FPS * SLOWER,))

    def test_all_options_fit_on_the_screen(self):
        self.game.state = 'options'
        self.frames()
        places = [place for line, place in self.level.ui.places]
        self.assertTrue(any(line.startswith('9: Slower game off') for line, _ in self.level.ui.places))
        self.assertLessEqual(places[-1].bottom, HEIGTH)


class SeeThroughOutlines(GameTest):
    def setUp(self):
        super().setUp()
        self.addCleanup(options.load)
        self.addCleanup(highscore.save_options, [])
        self.open_ground()

    def test_a_flickering_monster_is_as_pale_inside_its_outline_as_without(self):
        squid = self.monster('squid', 150, speed = 0, attack_radius = 0)
        self.frames()
        squid.image = squid.image.copy()
        squid.image.set_alpha(80)
        inside = pygame.mask.from_surface(squid.image)
        place = squid.rect.topleft - self.level.visible_sprites.offset
        def picture():
            self.level.visible_sprites.custom_draw(self.player)
            return self.game.screen.subsurface((place, squid.rect.size)).copy()
        plain = picture()
        options.toggle('outlines')
        outlined = picture()
        same = pygame.mask.from_threshold(outlined, (0, 0, 0), (1, 1, 1), plain)
        self.assertGreater(inside.count(), 500)
        self.assertEqual(same.overlap_area(inside, (0, 0)), inside.count())
        self.assertLess(same.count(), same.get_size()[0] * same.get_size()[1]) # the line is there

    def test_an_outline_is_not_drawn_anew_for_each_flicker(self):
        squid = self.monster('squid', 150, speed = 0, attack_radius = 0)
        options.toggle('outlines')
        self.frames(FPS) # every picture of it was seen
        before = draw_outline.cache_info().misses
        squid.hit_time = gameclock.now()
        squid.chill()
        self.frames(FPS * HIT_TIME // 1000)
        self.assertEqual(draw_outline.cache_info().misses, before)

class EitherShift(GameTest):
    def test_a_move_put_on_shift_works_with_both_keys(self):
        self.addCleanup(controls._changed.clear)
        self.open_ground()
        for chosen in (pygame.K_LSHIFT, pygame.K_RSHIFT):
            controls.reset_keys()
            controls.change_key('attack', chosen) # a dodge is on the space bar now
            for held in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                self.hold(held)
                self.frames()
                self.assertTrue(self.player.attacking, (chosen, held))
                self.assertFalse(self.player.dodging())
                self.hold()
                self.frames(FPS)

    def test_a_dodge_taken_off_shift_leaves_both_keys(self):
        self.addCleanup(controls._changed.clear)
        self.open_ground()
        controls.change_key('dodge', pygame.K_j)
        for held, dodges in ((pygame.K_LSHIFT, False), (pygame.K_RSHIFT, False), (pygame.K_j, True)):
            self.hold(held)
            self.frames()
            self.assertEqual(self.player.dodging(), dodges, held)

class QuickMenus(GameTest):
    def test_menus_dim_the_screen_without_a_new_sheet_each_time(self):
        ui, screen = self.level.ui, self.game.screen
        for page, strength in ((lambda: ui.banner('PAUSED', 'a line'), 180), (ui.help, 200), (lambda: ui.goals([]), 200)):
            page() # what is drawn only once is there now
            screen.fill((200, 120, 40))
            with mock.patch('ui.pygame.Surface', side_effect = AssertionError('a new sheet')):
                page()
            for place in ((3, 3), (WIDTH - 3, HEIGTH - 3)): # where nothing is written
                for value, before in zip(screen.get_at(place)[:3], (200, 120, 40)):
                    self.assertAlmostEqual(value, before * (1 - strength / 255), delta = 1)

class UnseenFrames(GameTest):
    def test_only_the_last_of_many_frames_is_painted_but_all_are_drawn(self):
        screen, draw, painted = self.game.screen, self.level.draw, []
        self.level.draw = lambda: (draw(), painted.append(screen.get_clip().size))
        self.frames(3)
        self.frames(1)
        self.frames(2, seen = False)
        whole, spot = (WIDTH, HEIGTH), (1, 1)
        self.assertEqual(painted, [spot, spot, whole, whole, spot, spot])
        self.assertEqual(screen.get_clip().size, whole)

    def test_the_picture_afterwards_is_the_same(self):
        self.addCleanup(setattr, helpers, '_ticks', helpers._ticks)
        def picture(play):
            random.seed(5)
            helpers._ticks = 10 ** 5
            gameclock.reset()
            self.game.level = Level(4)
            play()
            return pygame.image.tobytes(self.game.screen, 'RGB')
        self.assertTrue(picture(lambda: self.frames(90)) == picture(lambda: [self.frames() for _ in range(90)]))

if __name__ == '__main__':
    unittest.main()
