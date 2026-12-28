import subprocess
import unittest
from helpers import *
import options
import goals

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
