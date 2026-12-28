import pygame

# game time in milliseconds; it stands still while paused, so cooldowns do too
_paused_at = None
_paused_total = 0

def now():
    ticks = _paused_at if _paused_at is not None else pygame.time.get_ticks()
    return ticks - _paused_total

def pause():
    global _paused_at
    if _paused_at is None:
        _paused_at = pygame.time.get_ticks()

def resume():
    global _paused_at, _paused_total
    if _paused_at is not None:
        _paused_total += pygame.time.get_ticks() - _paused_at
        _paused_at = None

def reset():
    """Forget all pauses; for tools that start their own clock."""
    global _paused_at, _paused_total
    _paused_at, _paused_total = None, 0
