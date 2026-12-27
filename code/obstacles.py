import pygame

class ObstacleGroup(pygame.sprite.Group):
    """Obstacles never move, so their hitboxes are kept in one list that pygame can search quickly."""
    def __init__(self):
        super().__init__()
        self._count = None
        self._hitboxes = []

    def touching(self, area):
        """The hitboxes that overlap this area."""
        # tiles are only removed after the map is built (cut grass), so the size shows changes
        if self._count != len(self):
            self._hitboxes = [sprite.hitbox for sprite in self]
            self._count = len(self)
        return [self._hitboxes[i] for i in area.collidelistall(self._hitboxes)]
