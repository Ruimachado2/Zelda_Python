import subprocess
import unittest
from helpers import *
import gameclock
from unittest import mock
import main
from hazards import Hazard
from level import Level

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

class RandomInput(GameTest):
    def test_no_sequence_of_keys_breaks_the_game(self):
        r = random.Random(1)
        keys = [getattr(pygame, 'K_' + name) for name in 'a c d e f g h m o p r s t v w x 1 2 3 4 5 6 SPACE RETURN ESCAPE TAB LSHIFT MINUS EQUALS COMMA PERIOD'.split()]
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
            self.frames(seen = False)
            states.add(self.game.state)
            self.assertTrue(0 <= self.player.health <= self.player.max_health)
            self.assertTrue(0 <= self.player.energy <= self.player.max_energy)
        self.assertEqual(states, {'title', 'playing', 'paused', 'help', 'scores', 'options', 'goals'})

class Playtest(unittest.TestCase):
    def test_the_scripted_player_can_play(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
        import playtest
        line = playtest.play(('sword', 2, 'hd', 1, True, 15, 'Normal', False))
        self.assertIn('health', line)
        self.assertNotIn(' 0 of 35 killed', line)
        self.assertEqual(line, playtest.play(('sword', 2, 'hd', 1, True, 15, 'Normal', False))) # repeatable
        dead = line.replace('ran out of time', 'died')
        won = line.replace('ran out of time', 'won')
        self.assertEqual(playtest.summary([won, dead, won, won.replace('round 2', 'round 12')]), ['round 2: 2 of 3 won', 'round 12: 1 of 1 won'])

class LateRounds(GameTest):
    """Random play in the rounds that few people reach, where every kind of weather, boss and special monster appears."""
    def play(self, number):
        r = random.Random(number)
        self.game.level = Level(number, 0, list(DIFFICULTIES)[number % len(DIFFICULTIES)])
        self.player.max_health = self.player.health = 10 ** 5 # to see much of the round
        keys = [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN, pygame.K_SPACE, pygame.K_LSHIFT, pygame.K_e, pygame.K_f, pygame.K_v, pygame.K_r]
        level, draw = self.level, self.level.draw
        for frame in range(FPS * 12):
            level.draw = draw if frame % 20 == 0 else lambda: None
            if frame % 10 == 0:
                self.hold(*r.sample(keys, 3))
                self.player.energy = self.player.max_energy
                self.game.handle_event(pygame.event.Event(pygame.MOUSEWHEEL, y = r.choice((-1, 1))))
            if frame % 120 == 0: # into the middle of a fight
                enemy = r.choice(level.enemy_sprites.sprites())
                self.put(self.player, *enemy.home)
            if frame % 90 == 45:
                level.hit_enemy(r.choice(level.enemy_sprites.sprites()), 10 ** 6, object(), self.player.pos)
            self.frames()
            self.assertGreaterEqual(self.player.energy, 0)
            for one in (self.player, *level.enemy_sprites):
                self.assertTrue(level.visible_sprites.floor_rect.collidepoint(one.pos), (number, one))
        self.assertFalse(level.finished())

for number in (*range(2, 13), 15, 21, 24, 28, 35): # the last with night, rain and fog in turn
    setattr(LateRounds, f'test_round_{number}', lambda self, number = number: self.play(number))

class TryRound(GameTest):
    def test_it_starts_there_with_upgrades_and_saves_nothing_real(self):
        real = highscore.PATH
        self.addCleanup(setattr, highscore, 'PATH', real)
        game = main.main(['--round', '9', '--difficulty', 'Hard'])
        self.assertNotEqual(highscore.PATH, real)
        self.assertEqual((game.state, game.level.round_number, game.level.difficulty), ('playing', 9, 'Hard'))
        self.assertEqual(sum(game.level.player.taken(name) for name in UPGRADES), 8)
        self.assertEqual(game.level.player.health, game.level.player.max_health)
        game.level.player.health = 0
        game.frame()
        self.assertFalse(os.path.exists(real))

    def test_without_it_the_game_starts_at_the_title(self):
        self.assertEqual(main.main([]).state, 'title')
        with mock.patch('sys.stderr'), self.assertRaises(SystemExit):
            main.main(['--round', '0'])

class CleverPlaytest(unittest.TestCase):
    """The scripted player knows circles, frost and the healing pool."""
    def start(self, simple = False):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
        import playtest
        bot = playtest.Bot()
        self.addCleanup(bot.doCleanups)
        bot.start('sword', 1, '', 1, True, simple = simple)
        for i, enemy in enumerate(bot.level.enemy_sprites):
            bot.put(enemy, 20000 + i * 500, 20000)
        return bot

    def test_it_leaves_a_circle_before_it_hurts(self):
        for simple in (False, True):
            bot = self.start(simple)
            health = bot.player.health
            bot.level.storm = lambda: None
            bot.walk_keys = lambda me, place: [] # nowhere else to go
            bot.level.hazards.append(Hazard(bot.player.pos, STORM_RADIUS, STORM_WARNING, STORM_DAMAGE, 0, 'lightning', 'thunder'))
            for _ in range(FPS * 2):
                bot.step()
            self.assertEqual(bot.player.health, health - STORM_DAMAGE if simple else health)

    def test_it_slows_a_group_when_badly_hurt(self):
        for simple in (False, True):
            bot = self.start(simple)
            bot.player.health = 50
            bot.player.energy = FROST_COST
            for dx in (90, 120, 150):
                bot.monster('squid', dx, speed = 0, attack_radius = 0)
            for _ in range(3):
                bot.step()
            self.assertEqual(any(enemy.chilled() for enemy in bot.level.enemy_sprites), not simple)

    def test_it_walks_to_the_pool_when_badly_hurt(self):
        bot = self.start()
        bot.player.health, bot.player.energy = 50, 0
        bot.player.max_energy = PLAYER_ENERGY / 1000 # never enough to heal
        bot.player.heal = lambda amount: None # nor may a leaf on the way end its trouble
        for _ in range(FPS * 60):
            bot.step()
            if not bot.level.spring.full:
                return
        self.fail('it never got there')

class FreshClock(GameTest):
    def test_a_test_never_starts_before_time_zero(self):
        gameclock.pause()
        with mock.patch('gameclock.pygame.time.get_ticks', return_value = pygame.time.get_ticks() + 10 ** 6):
            gameclock.resume() # as after a long pause, with a clock that then starts again
        self.assertLess(gameclock.now(), 0)
        self.setUp()
        self.assertGreaterEqual(gameclock.now(), 0)


class ComparedPlaytest(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
        import playtest
        self.playtest = playtest

    def test_both_versions_are_put_side_by_side(self):
        lines = [f'sword   round {number}  seed {seed}  Normal  won after 9 s' for number in (2, 9) for seed in (1, 2)]
        worse = [lines[0], *(line.replace('won', 'died') for line in lines[1:3]), lines[3]]
        self.assertEqual(self.playtest.compare(lines, worse),
                         ['round 2: 2 of 2 won before, 1 of 2 won now', 'round 9: 2 of 2 won before, 1 of 2 won now', '2 of 4 games were exactly the same'])

    def test_the_other_version_is_played_with_the_same_options(self):
        line = 'sword   round 2  seed 3  Hard  won after 9 s'
        words = 'playtest.py --against older --weapons sword --rounds 2 --seeds 3 --difficulty Hard --no-dodge'.split()
        with (mock.patch('sys.argv', words), mock.patch('sys.stdout'), mock.patch.object(self.playtest.multiprocessing, 'Pool') as pool,
              mock.patch.object(self.playtest, 'play_other', return_value = [line]) as other):
            pool.return_value.__enter__.return_value.imap.return_value = [line]
            self.playtest.main()
            commit, again = other.call_args.args
            now = pool.return_value.__enter__.return_value.imap.call_args.args[1]
            with mock.patch('sys.argv', ['playtest.py', *again]):
                self.playtest.main()
            then = pool.return_value.__enter__.return_value.imap.call_args.args[1]
        self.assertEqual((commit, now), ('older', [('sword', 2, '', 3, False, 420, 'Hard', False)]))
        self.assertEqual(then, now)

if __name__ == '__main__':
    unittest.main()
