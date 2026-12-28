"""Runs the real game without a window, on a fake clock, so tests are fast and repeatable."""
import collections, os, random, sys, tempfile, unittest

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))

import pygame
import gameclock
import highscore
from main import Game
from minimap import MiniMap
from settings import *

_ticks = 0
_keys = collections.defaultdict(bool)
pygame.time.get_ticks = lambda: int(_ticks)
pygame.key.get_pressed = lambda: _keys
# opening a scaled window takes seconds on the dummy display, and every test opens one
_set_mode = pygame.display.set_mode
pygame.display.set_mode = lambda size, flags = 0: _set_mode(size)

class GameTest(unittest.TestCase):
    def setUp(self):
        random.seed(1)
        # never touch the player's real save file
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        highscore.PATH = os.path.join(folder.name, 'savegame.json')
        _keys.clear()
        MiniMap.shown, MiniMap.large = True, False # an earlier test may have hidden it
        gameclock.reset() # an earlier test may have paused, or even left a time before zero
        self.game = Game()
        self.game.handle_key(pygame.K_RETURN)
        self.level.fade_frames = 0 # or the first pictures would be dark

    @property
    def level(self):
        return self.game.level

    @property
    def player(self):
        return self.game.level.player

    def frames(self, count = 1, seen = True):
        """Only the last picture is painted, since nothing can look at the others. The code that draws them runs all the same."""
        global _ticks
        screen = self.game.screen
        try:
            for left in range(count - 1, -1, -1):
                screen.set_clip(None if seen and left == 0 else (0, 0, 1, 1))
                _ticks += 1000 / FPS
                self.game.frame()
        finally:
            screen.set_clip(None)

    def without_drawing(self):
        """For long tests that check nothing on the screen; it lasts for this round."""
        self.level.draw = lambda: None

    def hold(self, *keys):
        _keys.clear()
        for key in keys:
            _keys[key] = True

    def put(self, entity, x, y):
        entity.hitbox.center = (x, y)
        entity.pos.update(x, y)
        entity.rect.center = (x, y)

    def open_ground(self):
        """Remove scenery and move every monster far away."""
        self.level.obstacle_sprites.empty()
        for i, enemy in enumerate(self.level.enemy_sprites):
            self.put(enemy, 20000 + i * 500, 20000)

    def monster(self, name, dx, dy = 0, **stats):
        """Bring one monster near the player, optionally with changed stats."""
        enemy = next(e for e in self.level.enemy_sprites if e.name == name and e.pos.x >= 20000)
        enemy.stats = dict(enemy.stats, **stats)
        x, y = self.player.hitbox.center
        self.put(enemy, x + dx, y + dy)
        return enemy

    def swing(self, facing = 'right'):
        self.player.facing = facing
        self.player.start_attack()
        for _ in range(120):
            self.frames()
            if not self.player.attacking or self.level.won():
                return
        self.fail('the swing never ended')
