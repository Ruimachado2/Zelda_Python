from collections import deque
import pygame
from settings import *

class Navigator:
    """Finds the way around obstacles. One search from the player serves every monster."""
    def __init__(self, obstacle_sprites, max_steps = 16):
        self.obstacle_sprites = obstacle_sprites
        self.max_steps = max_steps
        self.steps = {} # cell -> number of steps to the player
        self.key = None

    def search_everywhere(self):
        self.max_steps = 200 # more than any way on the map, but not endless should there be a gap in its walls
        self.key = None # search again

    @staticmethod
    def cell_of(pos):
        return (int(pos[0]) // TILESIZE, int(pos[1]) // TILESIZE)

    @staticmethod
    def neighbours(cell):
        x, y = cell
        return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))

    def update(self, target):
        start = self.cell_of(target)
        # only search again if the player changed tile or grass was cut
        key = (start, len(self.obstacle_sprites))
        if key == self.key:
            return
        self.key = key

        blocked = set()
        for sprite in self.obstacle_sprites:
            area = sprite.hitbox.inflate(-8, -8)
            for x in range(area.left // TILESIZE, (area.right - 1) // TILESIZE + 1):
                for y in range(area.top // TILESIZE, (area.bottom - 1) // TILESIZE + 1):
                    blocked.add((x, y))

        self.steps = {start: 0}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            if self.steps[cell] >= self.max_steps:
                continue
            for nxt in self.neighbours(cell):
                if nxt not in self.steps and nxt not in blocked:
                    self.steps[nxt] = self.steps[cell] + 1
                    queue.append(nxt)

    def clear_line(self, start, end, size):
        """Can a box of this size walk straight from start to end?"""
        width, height = size
        # only look at obstacles near the line
        area = pygame.Rect(min(start[0], end[0]), min(start[1], end[1]),
                           abs(end[0] - start[0]) + 1, abs(end[1] - start[1]) + 1).inflate(width, height)
        return not any(
            hitbox.inflate(width - 2, height - 2).clipline(start, end)
            for hitbox in self.obstacle_sprites.touching(area))

    def next_point(self, hitbox, target):
        """Where a monster should head to get to target."""
        if self.clear_line(hitbox.center, target, hitbox.size):
            return target

        cell = self.cell_of(hitbox.center)
        options = [c for c in self.neighbours(cell) if c in self.steps]
        if not options:
            return target
        x, y = min(options, key = self.steps.get)
        return (x * TILESIZE + TILESIZE // 2, y * TILESIZE + TILESIZE // 2)
