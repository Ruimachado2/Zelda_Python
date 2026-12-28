"""Measures how long the game needs for one frame, without a window.

    python tools/measure_frames.py                  rounds 1, 6, 12 and 20
    python tools/measure_frames.py --rounds 5 --seconds 10

At 60 frames per second there are 16.7 ms for each. Showing the picture on a real screen comes on top.
"""
import argparse, os, sys, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tests'))
from helpers import *
from level import Level

class Measure(GameTest):
    def times(self, number, seconds):
        """Milliseconds for each frame of a fight among many monsters."""
        self.setUp()
        self.game.level = Level(number)
        self.player.max_health = self.player.health = 10 ** 6
        for place, enemy in enumerate(self.level.enemy_sprites.sprites()[:12]):
            self.put(enemy, *(self.player.pos + pygame.math.Vector2(250, 0).rotate(place * 30)))
        found = []
        keys = (pygame.K_LEFT, pygame.K_SPACE, pygame.K_RIGHT, pygame.K_e)
        for frame in range(seconds * FPS):
            self.hold(keys[frame // 20 % len(keys)])
            self.player.energy = self.player.max_energy
            start = time.perf_counter()
            self.frames()
            found.append((time.perf_counter() - start) * 1000)
        self.doCleanups()
        return sorted(found)

def main():
    parser = argparse.ArgumentParser(description = __doc__, formatter_class = argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rounds', nargs = '+', type = int, default = [1, 6, 12, 20])
    parser.add_argument('--seconds', type = int, default = 5, help = 'of game time for each round')
    args = parser.parse_args()
    for number in args.rounds:
        times = Measure().times(number, args.seconds)
        print(f'round {number:2}: {sum(times) / len(times):.1f} ms on average, {times[len(times) * 99 // 100]:.1f} ms in the slowest hundredth')

if __name__ == '__main__':
    main()
